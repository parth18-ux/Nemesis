import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router';
import { api } from '../api/client';
import type { SemResult } from '../api/types';
import { Icon } from '../components/Icon';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, KV, Loading, NumberField, PageHead, Panel, RunLink, Segmented, Tabs } from '../components/ui';
import { toSI } from '../features/fluids';
import { useImpact } from '../features/impact';
import { useAction, useQuery } from '../hooks/useApi';
import { decodeFile, loadImageGP, phiFrom, roughness } from '../lib/imagereader.mjs';
import { fmt } from '../utils/format';

const SAMPLES = [['D200_43', 'D200 textured'], ['S800_43', 'S800 textured'], ['REF-H_43', 'Smooth plate REF-H']] as const;
const ACCEPT = '.tif,.tiff,.png,.jpg,.jpeg,image/tiff,image/png,image/jpeg';
const TYPES = /\.(tiff?|png|jpe?g)$/i;

interface Decoded { width: number; height: number; gray: Uint8Array; mag: number | null }

function useDecoded(file: File | null) {
  const [img, set] = useState<{ d?: Decoded; error?: string; url?: string }>({});
  useEffect(() => {
    if (!file) { set({}); return }
    let live = true;
    decodeFile(file).then((d: Decoded) => {
      if (!live) return;
      const c = document.createElement('canvas'); const s = Math.min(1, 900 / d.width); c.width = Math.round(d.width * s); c.height = Math.round(d.height * s);
      const full = new OffscreenCanvas(d.width, d.height), fx = full.getContext('2d')!, id = fx.createImageData(d.width, d.height);
      for (let i = 0; i < d.gray.length; i++) { id.data[4 * i] = id.data[4 * i + 1] = id.data[4 * i + 2] = d.gray[i]; id.data[4 * i + 3] = 255 }
      fx.putImageData(id, 0, 0); c.getContext('2d')!.drawImage(full, 0, 0, c.width, c.height);
      set({ d, url: c.toDataURL('image/jpeg', 0.85) });
    }, (e: Error) => live && set({ error: e.message }));
    return () => { live = false };
  }, [file]);
  return img;
}

function Drop({ onFile, maxBytes }: { onFile: (f: File) => void; maxBytes?: number }) {
  const [over, setOver] = useState(false); const input = useRef<HTMLInputElement>(null);
  return (
    <div className={`dropzone${over ? ' over' : ''}`} role="button" tabIndex={0} onClick={() => input.current?.click()}
      onKeyDown={e => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), input.current?.click())}
      onDragOver={e => { e.preventDefault(); setOver(true) }} onDragLeave={() => setOver(false)}
      onDrop={e => { e.preventDefault(); setOver(false); const f = e.dataTransfer.files[0]; if (f) onFile(f) }}>
      <Icon name="upload" size={22} /><div><strong>Choose or drop an SEM image</strong></div>
      <div className="xs">Uncompressed TIFF, PNG or JPEG{maxBytes ? ` · up to ${(maxBytes / 1048576).toFixed(1)} MB on this server` : ''}</div>
      <input ref={input} type="file" accept={ACCEPT} hidden aria-label="SEM image file" onChange={e => { const f = e.target.files?.[0]; if (f) onFile(f); e.target.value = '' }} />
    </div>
  );
}

export default function Sem() {
  const [tab, setTab] = useState<'server' | 'browser' | 'gallery'>('server');
  return (
    <>
      <PageHead eyebrow="Surfaces" title="SEM measurement laboratory">
        Measure the plateau fraction φ (the flat, untextured share of the surface) from a top-view SEM image. The texture threshold was fixed on the
        Može et al. SEM images and has not been validated on other microscopes or imaging conditions. A successful measurement does not make a
        prediction made with it independently validated.
      </PageHead>
      <Tabs label="SEM tools" value={tab} onChange={setTab} options={[['server', 'Measure on the server'], ['browser', 'Private in-browser reader'], ['gallery', 'Dataset SEM images']]} />
      {tab === 'server' && <ServerMeasure />}
      {tab === 'browser' && <BrowserReader />}
      {tab === 'gallery' && <Gallery />}
    </>
  );
}

function ServerMeasure() {
  const health = useQuery('health', s => api.health({ signal: s }));
  const maxBytes = health.data?.services?.uploads.max_bytes ?? 30 * 1048576;
  const [file, setFile] = useState<File | null>(null);
  const [mode, setMode] = useState<'mag' | 'um'>('mag');
  const [mag, setMag] = useState(43); const [um, setUm] = useState(1.16);
  const [spacing, setSpacing] = useState<number>(NaN); const [crop, setCrop] = useState(0);
  const [fileErr, setFileErr] = useState<string | null>(null);
  const img = useDecoded(file);
  const m = useAction((signal, f: FormData) => api.semMeasure(f, { signal }));
  const nav = useNavigate(); const [, setImpact] = useImpact();

  const pick = (f: File, preset?: { crop: number; mag: number }) => {
    m.reset(); setFileErr(null);
    if (!TYPES.test(f.name)) { setFileErr('Only TIFF, PNG or JPEG images can be measured.'); return }
    if (f.size > maxBytes) { setFileErr(`This file is ${(f.size / 1048576).toFixed(1)} MB; this server accepts up to ${(maxBytes / 1048576).toFixed(1)} MB. ${health.data?.services?.uploads.note ?? ''}`); return }
    setFile(f); if (preset) { setCrop(preset.crop); setMode('mag'); setMag(preset.mag) }
  };
  const sample = async (n: string) => { 
    try { const r = await fetch(`/samples/${n}.png`); if (!r.ok) throw Error(); pick(new File([await r.blob()], `${n}.png`, { type: 'image/png' }), { crop: 2048 - 1880, mag: 43 }) }
    catch { setFileErr('The sample image could not be loaded.') }
  };

  const h = img.d?.height ?? 0;
  const errors = [
    ...(file ? [] : ['choose an image']),
    ...(mode === 'mag' ? (mag > 0 && mag <= 1e6 ? [] : ['magnification must be above 0']) : (um > 0 && um <= 1000 ? [] : ['µm per pixel must be above 0 and at most 1000'])),
    ...(Number.isFinite(spacing) && !(spacing > 0 && spacing <= 1e4) ? ['spacing must be above 0 and at most 10000 µm'] : []),
    ...(Number.isInteger(crop) && crop >= 0 && crop <= 5000 ? [] : ['bottom crop must be a whole number of pixels from 0 to 5000']),
    ...(h && h - crop < 64 ? ['less than 64 px would remain after the crop'] : []),
  ];
  const submit = (e: React.FormEvent) => {
    e.preventDefault(); if (errors.length || m.busy || !file) return;
    const f = new FormData(); f.append('file', file);
    if (mode === 'mag') f.append('magnification', String(mag)); else f.append('um_per_px', String(um));
    if (Number.isFinite(spacing)) f.append('spacing_um', String(spacing));
    f.append('crop_bottom_px', String(crop)); f.append('mask', 'true');
    m.run(f);
  };
  const r: SemResult | undefined = m.data;
  const usePhi = () => { if (!r) return; setImpact({ surface: 'custom', phi: +r.phi.toFixed(4), phi_sd: +r.phi_sd.toFixed(4) }); sessionStorage.setItem('model', 'unified_laan'); nav('/predict') };
  return (
    <div className="split">
      <form className="panel" onSubmit={submit} aria-label="SEM measurement inputs"><div className="panel-b stack">
        <Drop onFile={f => pick(f)} maxBytes={maxBytes} />
        <div className="row small"><span className="muted">Or a dataset sample:</span>{SAMPLES.map(([k, t]) => <button type="button" key={k} className="btn sm" onClick={() => sample(k)}>{t}</button>)}</div>
        {fileErr && <Alert tone="bad">{fileErr}</Alert>}
        {file && <div className="xs mono faint">{file.name} · {(file.size / 1048576).toFixed(2)} MB{img.d ? ` · ${img.d.width} × ${img.d.height} px` : ''}{img.d?.mag ? ` · TIFF says ${img.d.mag}×` : ''}</div>}
        <fieldset className="fields"><legend>Scale (exactly one)</legend>
          <Segmented label="Scale input" value={mode} onChange={setMode} options={[['mag', 'Magnification'], ['um', 'µm per pixel']]} />
          {mode === 'mag'
            ? <NumberField label="Magnification" unit="×" value={mag} onChange={setMag} hint="Converted with the Može instrument constant; other microscopes: give µm per pixel instead." />
            : <NumberField label="Pixel size" unit="µm/px" value={um} step={0.001} onChange={setUm} />}
          {img.d?.mag && mode === 'mag' && img.d.mag !== mag && <button type="button" className="btn sm" onClick={() => setMag(img.d!.mag!)}>Use {img.d.mag}× from the TIFF</button>}
        </fieldset>
        <fieldset className="fields"><legend>Optional</legend>
          <NumberField label="Track spacing" unit="µm" value={spacing} onChange={setSpacing} optional hint="Blank if unknown. With it the API also measures the pitch and the implied track width." />
          <NumberField label="Crop from bottom" unit="px" value={crop} step={1} onChange={setCrop} hint="Removes the microscope info bar (168 px on the dataset JEOL images, 0 for none)." />
        </fieldset>
        {file && errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
        <button className="btn primary block" disabled={!!errors.length || m.busy}>{m.busy ? <><span className="spinner" />Measuring</> : 'Measure φ'}</button>
        <div className="xs faint">POST /api/sem/measure · multipart upload. The image is sent to the API and its parameters are stored in the run history; the image itself is not stored.</div>
      </div></form>
      <div className="stack">
        <Panel title="Image" sub={img.d ? 'Shaded band = cropped away before measurement' : undefined}>
          {img.error && <Alert tone="bad" title="Cannot preview this file">{img.error}. The server may still read it.</Alert>}
          {!file && <Empty>No image yet.</Empty>}
          {img.url && img.d && (
            <div className="grid g2">
              <figure style={{ margin: 0 }}><div style={{ position: 'relative' }}>
                <img src={img.url} alt="Uploaded SEM image" style={{ borderRadius: 6, width: '100%' }} />
                {crop > 0 && <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: `${Math.min(100, crop / img.d.height * 100)}%`, background: 'repeating-linear-gradient(45deg, rgba(240,127,127,.45) 0 6px, rgba(240,127,127,.15) 6px 12px)', borderTop: '2px solid var(--bad)', borderRadius: '0 0 6px 6px' }} />}</div>
                <figcaption className="xs faint">Input</figcaption>
              </figure>
              <figure style={{ margin: 0 }}>
                {r?.mask_png ? <img src={r.mask_png} alt="Texture mask: dark is laser track, light is flat plateau" style={{ borderRadius: 6, width: '100%', imageRendering: 'pixelated' }} />
                  : <div className="empty" style={{ aspectRatio: `${img.d.width} / ${Math.max(1, img.d.height - crop)}`, border: '1px dashed var(--line)', borderRadius: 6 }}>Texture mask appears after measurement</div>}
                <figcaption className="xs faint">Texture mask (middle setting): dark = laser track, light = plateau</figcaption>
              </figure>
            </div>
          )}
        </Panel>
        <Panel title="Measurement">
          {m.error && <ErrorBox error={m.error} what="SEM measurement" />}
          {m.busy && <Loading label="Measuring on the server" lines={3} />}
          {!r && !m.busy && !m.error && <Empty>Results appear here.</Empty>}
          {r && <div className="stack">
            <div className="row" style={{ gap: 24, alignItems: 'flex-end' }}>
              <div><div className="stat"><div className="k">Plateau fraction φ</div></div><div className="hero-number" data-testid="phi">{fmt(r.phi, 3)}</div></div>
              <div className="stat"><div className="k">± SD over 9 settings</div><div className="v">{fmt(r.phi_sd, 3)}</div></div>
            </div>
            <KV rows={[['Pixel size used', `${fmt(r.um_per_px, 4)} µm/px`], ['Measured area', r.image_px ? `${r.image_px[0]} × ${r.image_px[1]} px after crop` : '–'],
              ['Measured pitch', r.pitch_um === null ? (Number.isFinite(spacing) ? 'not measurable (fewer than 3 periods in view, or no clear period)' : 'give a spacing to measure it') : `${fmt(r.pitch_um, 1)} µm`],
              ['Implied track width', r.width_um === null ? '–' : `${fmt(r.width_um, 1)} µm`]]} />
            <Alert tone="warn" title="Measurement warning from the API"><p>{r.warning}</p></Alert>
            <div className="row"><button className="btn" onClick={usePhi}>Predict with this φ</button><span className="xs faint">Opens the prediction lab with a custom surface (DI3 model). Set the channel depth there.</span></div>
            <RunLink id={m.runId} />
          </div>}
        </Panel>
      </div>
    </div>
  );
}

interface ImgMeta { reader: { threshold: number; window_um: number; um_per_px_43x: number; footer_y: number; tolerance: number }; n: number; loso: { rmse: number; coverage: number } }

function BrowserReader() {
  const [file, setFile] = useState<File | null>(null);
  const img = useDecoded(file);
  const [um, setUm] = useState(1.157); const [footer, setFooter] = useState(0); const [force, setForce] = useState(false);
  const [s] = useImpact();
  const [model, setModel] = useState<{ meta?: ImgMeta; gp?: ReturnType<typeof loadImageGP>; error?: string }>({});
  const [out, setOut] = useState<{ phi?: number; pred?: ReturnType<ReturnType<typeof loadImageGP>['predict']>; error?: string; busy?: boolean }>({});
  useEffect(() => {
    let live = true;
    Promise.all([fetch('/models/image_only.json').then(r => r.json()), fetch('/models/image_only.L.bin').then(r => r.arrayBuffer())]).then(([meta, L]) => {
      if (!live) return;
      if (L.byteLength !== meta.n * (meta.n + 1) / 2 * 8) throw Error('model download incomplete');
      setModel({ meta, gp: loadImageGP(meta, new Float64Array(L)) });
    }).catch(e => live && setModel({ error: e.message }));
    return () => { live = false };
  }, []);
  useEffect(() => { if (img.d?.mag) { setUm(+(500 / 432 * 43 / img.d.mag).toFixed(3)); setFooter(img.d.height === 2048 ? 1880 : 0) } }, [img.d]);
  const sample = async (n: string) => { const b = await fetch(`/samples/${n}.png`).then(r => r.blob()); setFile(new File([b], `${n}.png`)); setUm(1.157); setFooter(1880); setOut({}) };
  const read = () => {
    if (!img.d || !model.gp || !model.meta) return;
    const cal = model.meta.reader.um_per_px_43x;
    if (!force && Math.abs(um / cal - 1) > model.meta.reader.tolerance) { setOut({ error: `Pixel size ${fmt(um, 3)} µm/px is far from the calibrated ${fmt(cal, 3)} µm/px (about 43×). Use an image near 43×, or tick "Read anyway".` }); return }
    setOut({ busy: true });
    setTimeout(() => {
      try {
        const map = roughness(img.d, um, footer, model.meta!.reader.window_um), phi = phiFrom(map, model.meta!.reader.threshold);
        setOut({ phi, pred: model.gp!.predict({ phi, D_mm: s.D_mm, V: s.V, ...toSI(s) }) });
      } catch (e) { setOut({ error: (e as Error).message }) }
    }, 20);
  };
  const p = out.pred;
  return (
    <div className="split">
      <div className="panel"><div className="panel-b stack">
        <Alert tone="info" title="Nothing leaves your browser">This reader and its image-only GP run on this page. The model weights are downloaded once; the image is never uploaded and nothing is stored in the run history.</Alert>
        <div className="row"><EvidenceBadge level="experimental" /><Badge tone="muted" plain>Image GP: φ read from SEM, near 43× only</Badge></div>
        <Drop onFile={f => { setFile(f); setOut({}) }} />
        <div className="row small"><span className="muted">Samples:</span>{SAMPLES.map(([k, t]) => <button type="button" key={k} className="btn sm" onClick={() => sample(k)}>{t}</button>)}</div>
        <div className="fields two">
          <NumberField label="Pixel size" unit="µm/px" value={um} step={0.001} onChange={setUm} />
          <NumberField label="Crop below row" unit="px" value={footer} step={1} onChange={setFooter} hint="1880 for the JEOL images, 0 for none" />
        </div>
        <label className="check"><input type="checkbox" checked={force} onChange={e => setForce(e.target.checked)} /><span>Read anyway if the pixel size is not near 43× (φ will be biased)</span></label>
        <div className="xs faint">The impact (fluid, D₀ = {fmt(s.D_mm, 2)} mm, V = {fmt(s.V, 2)} m/s) comes from the prediction lab inputs.</div>
        {model.error && <Alert tone="bad">Could not load the image model: {model.error}</Alert>}
        <button className="btn primary block" disabled={!img.d || !model.gp || out.busy} onClick={read}>{!model.gp && !model.error ? <><span className="spinner" />Loading model</> : out.busy ? <><span className="spinner" />Reading</> : 'Read φ and predict'}</button>
      </div></div>
      <div className="stack">
        <Panel title="Result" sub="Computed in this browser">
          {out.error && <Alert tone="bad">{out.error}</Alert>}
          {img.url && <img src={img.url} alt="Selected SEM image" style={{ borderRadius: 6, maxHeight: 280, objectFit: 'contain', marginBottom: 12 }} />}
          {!p && !out.error && <Empty>Choose an image and read it.</Empty>}
          {p && out.phi !== undefined && <div className="stack">
            <div className="row" style={{ gap: 28, alignItems: 'flex-end' }}>
              <div><div className="stat"><div className="k">Predicted βmax</div></div><div className="hero-number">{fmt(p.beta, 3)}</div></div>
              <div className="stat"><div className="k">90% interval</div><div className="v" style={{ fontSize: 'var(--fs-lg)' }}>{fmt(p.lo, 3)} to {fmt(p.hi, 3)}</div></div>
              <div className="stat"><div className="k">φ from image</div><div className="v" style={{ fontSize: 'var(--fs-lg)' }}>{fmt(out.phi, 3)}</div></div>
            </div>
            {p.reasons.length > 0 ? <Alert tone="warn" title="Reliability"><ul>{p.reasons.map((x: string) => <li key={x}>{x}</li>)}</ul></Alert> : <Badge tone="ok">Within measured support</Badge>}
            {model.meta && <p className="xs faint">Model card (image_only.json): held-out surfaces RMSE {fmt(model.meta.loso.rmse, 4)}, interval coverage {fmt(model.meta.loso.coverage * 100, 1)}%.</p>}
          </div>}
        </Panel>
      </div>
    </div>
  );
}

function Gallery() {
  const summary = useQuery('result:summary', s => api.result<{ images: number; magnifications: number[]; encoder: string; training_targets: string; protocol: string }>('summary', { signal: s }));
  const surf = useQuery('surfaces', s => api.surfaces({ signal: s }));
  const names = useMemo(() => Object.keys(surf.data ?? {}), [surf.data]);
  const [sel, setSel] = useState('D200');
  return (
    <div className="stack">
      <Panel title={`Dataset SEM views of ${sel}`} sub="43×, 100× and 350× · Može et al. (2025)">
        <div className="thumbs" style={{ marginBottom: 16 }}>{names.map(n => <button key={n} className="thumb" aria-pressed={n === sel} onClick={() => setSel(n)}><img src={`/sem/${n}_43.jpg`} alt="" loading="lazy" /><div><span>{n}</span><span className="mono">φ {fmt(surf.data?.[n].phi, 2)}</span></div></button>)}</div>
        <div className="grid g3">{[43, 100, 350].map(m => <figure key={m} style={{ margin: 0 }}><img src={`/sem/${sel}_${m}.jpg`} alt={`${sel} SEM at ${m} times`} loading="lazy" style={{ borderRadius: 6 }} /><figcaption className="xs faint">{sel} · {m}×</figcaption></figure>)}</div>
      </Panel>
      <Panel title="SEM CNN + GP (experimental model)" sub="GET /api/results/summary">
        {summary.loading && <Loading lines={3} />}{summary.error && <ErrorBox error={summary.error} what="SEM model summary" />}
        {summary.data && <KV rows={[['Images', String(summary.data.images)], ['Magnifications', summary.data.magnifications.join(', ') + '×'], ['Encoder', summary.data.encoder], ['Targets', summary.data.training_targets], ['Protocol', summary.data.protocol]]} />}
        <p className="xs faint" style={{ marginTop: 12 }}>Choose “SEM CNN + GP” in the prediction lab to use it on a dataset surface. Its targets are geometry-based proxy labels, not new independent measurements.</p>
      </Panel>
    </div>
  );
}
