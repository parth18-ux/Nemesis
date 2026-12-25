import { useEffect, useRef, useState } from 'react';
import { api } from '../api/client';
import type { ImpactIn } from '../api/types';
import { intervalOf } from '../api/types';
import { XYChart } from '../charts/charts';
import { Icon } from '../components/Icon';
import { Alert, Badge, Empty, ErrorBox, KV, NumberField, PageHead, Panel, SelectField } from '../components/ui';
import { toSI } from '../features/fluids';
import { FluidFields, useImpact, useReference } from '../features/impact';
import { PredictionView } from '../features/PredictionView';
import { useAction } from '../hooks/useApi';
import { analyse, grabFrames } from '../lib/video.mjs';
import { fmt } from '../utils/format';

interface Clip { W: number; H: number; scale: number; frames: Uint8Array[] }
interface Truth { D0_mm: number; V: number; beta_max: number; note: string }
type Measured = ReturnType<typeof analyse>;

export default function Video() {
  const { fluids, release } = useReference();
  const [s, set] = useImpact();
  const [fps, setFps] = useState(5000); const [scale, setScale] = useState(0.03); const [row, setRow] = useState(NaN);
  const [clip, setClip] = useState<Clip | null>(null); const [name, setName] = useState(''); const [truth, setTruth] = useState<Truth | null>(null);
  const [m, setM] = useState<Measured | null>(null); const [err, setErr] = useState<string | null>(null); const [busy, setBusy] = useState<string | null>(null);
  const input = useRef<HTMLInputElement>(null);
  const pred = useAction((signal, b: ImpactIn) => api.predict(b, { signal }));
  const surface = s.surface === 'custom' ? 'D200' : s.surface;

  const load = async (f: Blob, label: string, t: Truth | null) => {
    setErr(null); setM(null); setClip(null); pred.reset(); setName(label); setTruth(t); setBusy('Reading frames');
    try { setClip(await (grabFrames as (f: Blob, o: { onProgress: (p: number) => void }) => Promise<unknown>)(f, { onProgress: (p: number) => setBusy(`Reading frames ${Math.round(p * 100)}%`) }) as Clip) }
    catch (e) { setErr((e as Error).message) } finally { setBusy(null) }
  };
  useEffect(() => {
    if (!clip) return; setErr(null); pred.reset();
    if (!(fps > 0) || !(scale > 0)) { setM(null); setErr('Give a frame rate and a scale above 0.'); return }
    try { setM(analyse(clip as never, fps, scale / clip.scale, { baseline: (Number.isFinite(row) ? Math.round(row * clip.scale) : null) as never })) } catch (e) { setM(null); setErr((e as Error).message) }
  }, [clip, fps, scale, row]); // eslint-disable-line react-hooks/exhaustive-deps
  const sample = async () => {
    setFps(5000); setScale(0.03); setRow(NaN); setBusy('Loading test video');
    try { const [t, v] = await Promise.all([fetch('/samples/impact_sample.truth.json').then(r => r.json()), fetch('/samples/impact_sample.webm').then(r => r.blob())]); await load(v, 'synthetic test video', t) }
    catch { setBusy(null); setErr('The test video could not be loaded.') }
  };
  const p = pred.data, iv = p && intervalOf(p), inside = m && iv && m.beta_max >= iv.lower && m.beta_max <= iv.upper;
  return (
    <>
      <PageHead eyebrow="Simulation and records" title="Video measurement">
        Measure D₀, V and β<sub>max</sub> from a backlit side view of an impact. The video is read in your browser and never uploaded. Only the measured
        D₀ and V go to the API when you ask for a prediction.
      </PageHead>
      <div className="split">
        <div className="panel"><div className="panel-b stack">
          <div className="dropzone" role="button" tabIndex={0} onClick={() => input.current?.click()} onKeyDown={e => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), input.current?.click())}
            onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f) load(f, f.name, null) }}>
            <Icon name="video" size={22} /><div><strong>Choose or drop a video</strong></div><div className="xs">MP4 (H.264) or WebM · dark drop, bright background</div>
            <input ref={input} type="file" accept="video/*" hidden aria-label="Impact video file" onChange={e => { const f = e.target.files?.[0]; if (f) load(f, f.name, null); e.target.value = '' }} />
          </div>
          <button className="btn sm" onClick={sample} disabled={!!busy}>Try the synthetic test video (known answer)</button>
          <div className="fields two">
            <NumberField label="Camera frame rate" unit="fps" value={fps} onChange={setFps} hint="Capture rate, not playback" />
            <NumberField label="Scale" unit="mm/px" value={scale} step={0.001} onChange={setScale} hint="From a calibration object" />
            <NumberField label="Substrate row" unit="px" value={row} onChange={setRow} optional hint="Blank = automatic" />
          </div>
          <FluidFields s={s} set={set} fluids={fluids} />
          <SelectField label="Surface" value={surface} onChange={v => set({ surface: v })}>{Object.keys(release?.surfaces ?? { D200: 0 }).map(n => <option key={n}>{n}</option>)}</SelectField>
        </div></div>
        <div className="stack">
          <Panel title="Measured from the video" sub={name || undefined} actions={m && <Badge tone="ok">Measured</Badge>}>
            {busy && <span className="row muted small" role="status"><span className="spinner" />{busy}</span>}
            {err && <Alert tone="bad" title="Could not measure this video">{err}</Alert>}
            {!m && !busy && !err && <Empty>Choose a video, or try the test video.</Empty>}
            {m && <div className="stack">
              <div className="grid g3">
                {([['β_max', m.beta_max, 3, '', truth?.beta_max], ['D₀', m.D0_mm, 3, 'mm', truth?.D0_mm], ['V', m.V, 3, 'm/s', truth?.V]] as const).map(([k, v, d, u, t]) =>
                  <div className="stat" key={k}><div className="k">{k}</div><div className="v" data-testid={`video-${k}`}>{fmt(v, d)}{u && <small>{u}</small>}</div>{t !== undefined && <div className="s">known answer {t}</div>}</div>)}
              </div>
              <XYChart ariaLabel="Measured spreading diameter over time" xLabel="Time after contact (ms)" yLabel="D (mm)" height={240} lines={[{ id: 'd', points: m.series.map((q: { t_ms: number; D_mm: number }) => [q.t_ms, q.D_mm] as [number, number]) }]} />
              <KV rows={[['Frames', String(m.frames)], ['Contact frame', String(m.contact)], ['Substrate row', `${Math.round((m.baseline ?? 0) / (clip?.scale ?? 1))} px`], ['Time of β_max', `${fmt(m.t_max_ms, 2)} ms`]]} />
              {truth && <p className="xs faint" style={{ margin: 0 }}>This clip is synthetic, made to test the measurement. {truth.note}.</p>}
              <button className="btn primary" disabled={pred.busy} onClick={() => pred.run({ D_mm: m.D0_mm, V: m.V, ...toSI(s), surface, model: 'baseline' })}>{pred.busy ? 'Predicting' : 'Compare with the baseline prediction'}</button>
            </div>}
          </Panel>
          {pred.error && <ErrorBox error={pred.error} what="Prediction" />}
          {p && m && <Panel title={`Prediction for ${surface}`}><div className="stack">
            <Alert tone={inside ? 'ok' : 'warn'}>{inside ? 'The measured value lies inside the 90% interval.' : 'The measured value lies outside the 90% interval.'} Measured {fmt(m.beta_max, 3)}, predicted {fmt(p.beta_max, 3)}.</Alert>
            <PredictionView p={p} modelKey="baseline" runId={pred.runId} compact /></div></Panel>}
        </div>
      </div>
    </>
  );
}
