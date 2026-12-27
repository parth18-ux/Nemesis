import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client';
import type { CurvePoint, DatasetName } from '../api/types';
import { NAV } from '../app/nav';
import { Bars, DropScale, Legend, XYChart } from '../charts/charts';
import { Icon } from '../components/Icon';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, levelFromStatus, Loading, Num, Provenance, SelectField, Slider } from '../components/ui';
import { MODEL_EVIDENCE, MODEL_LABEL, toSI } from '../features/fluids';
import { useReference } from '../features/impact';
import { useQuery } from '../hooks/useApi';
import { ago, fmt, pct, sci } from '../utils/format';
import { summary } from './Runs';

interface Bench { metrics: { model: string; label: string; loso_rmse: number; nominal_coverage: number; per_surface: Record<string, number> }[]; selected: string }
interface G2 { splits: { LOFFO: Record<string, { rmse: number; n: number }> } }

export default function Overview() {
  const health = useQuery('health', s => api.health({ signal: s }));
  const meta = useQuery('metadata', s => api.metadata({ signal: s }));
  const bench = useQuery('result:benchmark', s => api.result<Bench>('benchmark', { signal: s }));
  const base = bench.data?.metrics.find(m => m.model === bench.data!.selected);
  const refh = meta.data?.release.candidates[meta.data.release.selected]?.refh;
  return (
    <>
      <section className="hero bleed" data-theme="dark">
        <div className="media"><img src="/sem/D200_43.jpg" alt="" fetchPriority="high" /><span className="scan" /></div>
        <div className="inner">
          <div className="hero-copy">
            <div className="eyebrow">Droplet Intelligence 3.2 · Thapar Institute</div>
            <h1>How far will a drop spread on a surface nobody has tested?</h1>
            <p>A physics informed Gaussian process predicts the maximum spreading ratio β<sub>max</sub> on laser textured aluminium it has never seen, and says how far to trust each number.</p>
            <div className="row"><Link className="btn primary lg" to="/predict">Open the prediction lab</Link><Link className="btn lg" to="/research">See the evidence</Link></div>
          </div>
          <aside className="hero-card" aria-label="Held-out results">
            <h2>Held-out results</h2>
            <HeroStat v={base?.loso_rmse} f={x => fmt(x, 3)} t="RMSE on unseen surfaces" s={base ? `β units, ${Object.keys(base.per_surface).length} surfaces, each left out in turn` : ''} />
            <HeroStat v={base?.nominal_coverage} f={x => pct(x, 0)} t="Inside the 90% interval" s="unseen textured surfaces" />
            <HeroStat v={refh?.coverage} f={x => pct(x, 0)} t="Same check, smooth plate" s="this is where the model stops working" warn />
          </aside>
        </div>
        <img className="sr-only" src="/sem/D200_43.jpg" alt="Background: electron micrograph of laser textured aluminium, surface D200, at 43 times magnification" />
      </section>
      {health.error && <div className="home-err"><ErrorBox error={health.error} what="Connecting to the API" onRetry={health.reload} /></div>}
      {(bench.error || meta.error) && <div className="home-err"><ErrorBox error={bench.error ?? meta.error} what="Loading results" /></div>}
      <Instrument />
      <Proof base={base} refh={refh} />
      <section className="home-sec">
        <div className="sec-head"><div><div className="eyebrow">Workspace</div><h2>From one drop to a research programme</h2></div></div>
        <div className="tools">{NAV.flatMap(g => g.items).filter(i => i.to !== '/').map(i => (
          <Link key={i.to} to={i.to} className="tool" data-theme="dark"><img src={`/sem/${i.sem}.jpg`} alt="" loading="lazy" /><span className="tool-t"><Icon name={i.icon} size={20} /><strong>{i.label}</strong><Icon name="arrow" size={18} /></span><span className="tool-b">{i.blurb}</span></Link>))}</div>
      </section>
      <System />
    </>
  );
}

function HeroStat({ v, f, t, s, warn }: { v?: number; f: (x: number) => string; t: string; s: string; warn?: boolean }) {
  return <div className={`hs${warn ? ' warn' : ''}`}><div className="v">{v === undefined ? <span className="skeleton" /> : <Num v={v} f={f} />}</div><div><strong>{t}</strong><small>{s}</small></div></div>;
}

function useSeen() {
  const ref = useRef<HTMLElement>(null), [seen, set] = useState(false);
  useEffect(() => {
    if (!ref.current || typeof IntersectionObserver === 'undefined') return;
    const o = new IntersectionObserver(([e]) => { if (e.isIntersecting) { set(true); o.disconnect() } }, { rootMargin: '120px' });
    o.observe(ref.current); return () => o.disconnect();
  }, []);
  return [ref, seen] as const;
}

const V = { min: 0.5, max: 1.7, n: 61 }, step = (V.max - V.min) / (V.n - 1);
/** Drop size measured with each fluid (Može et al. means, rounded): the model has not seen water drops of glycerol size. */
const dropFor = (glycerol: string) => Number(glycerol) >= 60 ? 2.3 : 2.5;
interface Sweep { pts: CurvePoint[]; surface: string; fluid: string }

/** Every slider stop is one of the 61 speeds the API was asked for, so each number shown is a model answer, never an interpolation. */
function Instrument() {
  const [ref, seen] = useSeen();
  const { surf, fluids } = useReference();
  const [surface, setSurface] = useState('D200'), [fl, setFl] = useState('0'), [i, setI] = useState(35);
  const f = fluids.find(x => x.key === fl);
  const q = useQuery<Sweep>(seen && f ? `home:${surface}:${fl}` : null, async signal => {
    const r = await api.curve({ D_mm: dropFor(fl), V: 1, ...toSI(f!), surface, model: 'baseline', V_min: V.min, V_max: V.max, n: V.n }, { signal });
    return { ...r, data: { pts: r.data, surface, fluid: f!.label } };
  });
  const d = q.data, p = d?.pts[i], D_mm = dropFor(fl);
  const names = Object.keys(surf.data ?? {});
  return (
    <section className="home-sec" ref={ref} aria-label="Live instrument">
      <div className="sec-head"><div><div className="eyebrow">Live prediction</div><h2>Drop it on any surface</h2></div>
        <p>Choose one of the measured surfaces and move the speed. Each position is an answer from the baseline model for a {D_mm} mm drop.</p></div>
      <div className="strip" role="group" aria-label="Surface">{names.map(n => <button key={n} type="button" className="thumb" aria-pressed={n === surface} onClick={() => setSurface(n)}><img src={`/sem/${n}_43.jpg`} alt="" loading="lazy" /><div><span>{n}</span></div></button>)}</div>
      <div className={`instrument${q.loading && d ? ' busy' : ''}`}>
        <div className="read">
          <div className="stat"><div className="k">Predicted β<sub>max</sub> · {d ? `${d.fluid} on ${d.surface}` : 'waking the model'}</div></div>
          <div className="hero-number">{p ? fmt(p.beta_max, 3) : <span className="skeleton" style={{ display: 'block', height: '.8em', width: '2.2em' }} />}</div>
          {p && <div className="row"><span className="interval-text">{fmt(p.lower, 3)} to {fmt(p.upper, 3)}</span><Badge tone={p.within ? 'ok' : 'warn'}>{p.within ? 'Within measured support' : 'Outside measured support'}</Badge></div>}
          {p && <DropScale beta={p.beta_max} lo={p.lower} hi={p.upper} D_mm={D_mm} />}
          <div className="field"><label htmlFor="home-v"><span>Impact speed</span><span className="unit">{fmt(V.min + i * step, 2)} m/s</span></label><Slider id="home-v" min={0} max={V.n - 1} value={i} onChange={setI} /></div>
          <SelectField label="Fluid" value={fl} onChange={setFl}>{fluids.map(x => <option key={x.key} value={x.key}>{x.label}</option>)}</SelectField>
        </div>
        <div className="draw">
          {q.error && <ErrorBox error={q.error} what="Live prediction" onRetry={q.reload} />}
          {!d && !q.error && <Loading label="Computing the curve" lines={6} />}
          {d && p && <>
            <XYChart ariaLabel="Predicted maximum spreading ratio against impact speed with 90% interval" xLabel="Impact speed (m/s)" yLabel="βmax" height={400}
              bands={[{ id: 'b', points: d.pts.map(x => [x.V, x.lower, x.upper]) }]} lines={[{ id: 'l', points: d.pts.map(x => [x.V, x.beta_max]) }]}
              points={[{ x: p.V, y: p.beta_max, r: 7 }]} vline={{ x: p.V }}
              tip={v => { const x = d.pts.reduce((a, b) => Math.abs(b.V - v) < Math.abs(a.V - v) ? b : a); return <>{fmt(x.V, 2)} m/s<br />β {fmt(x.beta_max, 3)} [{fmt(x.lower, 3)}, {fmt(x.upper, 3)}]</> }} />
            <div className="row between"><Legend items={[{ label: 'Predicted βmax', color: 'var(--accent)' }, { label: '90% interval', color: 'var(--band)' }]} /><Provenance><code>/api/predict/curve</code></Provenance></div></>}
        </div>
      </div>
    </section>
  );
}

type Claim = 'surfaces' | 'uncertainty' | 'physics' | 'data';

/** Four claims, each with the chart that supports or limits it. */
function Proof({ base, refh }: { base?: Bench['metrics'][number]; refh?: { rmse: number; coverage: number } }) {
  const g2 = useQuery('result:g2_wet_transfer', s => api.result<G2>('g2_wet_transfer', { signal: s }));
  const sets = useQuery('datasets', s => api.datasets({ signal: s }));
  const [c, setC] = useState<Claim>('surfaces');
  const lo = g2.data?.splits.LOFFO, n = sets.data?.loso.n_rows;
  const per = useMemo(() => Object.entries(base?.per_surface ?? {}).sort((a, b) => a[1] - b[1]), [base]);
  const claims: { k: Claim; v?: number; f: (x: number) => string; t: string; s: string }[] = [
    { k: 'surfaces', v: base?.loso_rmse, f: x => fmt(x, 3), t: 'Cross-surface prediction', s: 'RMSE on a surface the model never saw' },
    { k: 'uncertainty', v: base?.nominal_coverage, f: x => pct(x, 0), t: 'Model uncertainty', s: 'of unseen impacts inside the 90% interval' },
    { k: 'physics', v: lo?.laanA_th_only.rmse, f: x => fmt(x, 3), t: 'Physics informed', s: 'RMSE on fluid families left out of the fit' },
    { k: 'data', v: n, f: x => Math.round(x).toLocaleString('en-GB'), t: 'Experimental validation', s: 'measured impacts predicted while held out' },
  ];
  const view: Record<Claim, ReactNode> = {
    surfaces: per.length > 0 && <><h3>Error on each surface when it was hidden from training</h3>
      <Bars ariaLabel="Held-out RMSE for each surface" rows={per.map(([k, v], i) => ({ label: k, value: v, highlight: i < per.length - 1, tone: i === per.length - 1 ? 'var(--warn)' : undefined }))} format={v => fmt(v, 3)} />
      <p>{per.at(-1)![0]}, the hardest case, is about {fmt(per.at(-1)![1] / per[0][1], 1)} times harder than {per[0][0]}. RMSE in units of β.</p></>,
    uncertainty: base && refh && <><h3>Share of impacts inside the 90% interval</h3>
      <Bars ariaLabel="Interval coverage on textured and smooth surfaces" max={1} target={0.9} rows={[{ label: 'Unseen textured surfaces', value: base.nominal_coverage, highlight: true }, { label: 'Smooth plate REF-H', value: refh.coverage, tone: 'var(--warn)' }]} format={v => pct(v, 1)} />
      <p>The dashed line marks 90%. On the smooth hydrophobic plate the interval is too narrow, because wettability is not an input to this model.</p></>,
    physics: lo && <><h3>Error on fluid families the fit never saw</h3>
      <Bars ariaLabel="RMSE on unseen fluid families by physics model" rows={[['laanA_th_only', 'Laan with contact angle'], ['laan_pub', 'Published Laan'], ['pf_only', 'Energy balance']].map(([k, l], i) => ({ label: l, value: lo[k].rmse, highlight: !i }))} format={v => fmt(v, 3)} />
      <p>Two constants added to a published formula carry over to new liquids better than the original. Tested on {lo.laanA_th_only.n} impacts from another laboratory (Panjan et al. 2026).</p></>,
    data: sets.data && <><h3>What stands behind the numbers</h3>
      <ul className="list">{(Object.keys(sets.data) as DatasetName[]).map(k => { const d = sets.data![k]; return <li key={k}><div className="row between"><Badge tone={d.kind === 'measured' ? 'ok' : d.kind === 'simulated' ? 'sim' : 'info'}>{d.kind}</Badge><span className="mono">{d.n_rows.toLocaleString('en-GB')} rows</span></div><div className="small muted">{d.source}</div></li> })}</ul></>,
  };
  return (
    <section className="home-sec" aria-label="Evidence">
      <div className="sec-head"><div><div className="eyebrow">Evidence</div><h2>Tested on what it had not seen</h2></div><p>Four claims. Choose one to see the result behind it, including where it fails.</p></div>
      {(g2.error || sets.error) && <ErrorBox error={g2.error ?? sets.error} what="Loading evidence" />}
      <div className="proof">
        <div className="claims" role="group" aria-label="Claims">{claims.map(x => (
          <button key={x.k} type="button" className="claim" aria-pressed={c === x.k} onClick={() => setC(x.k)}><span className="v">{x.v === undefined ? <span className="skeleton" /> : <Num v={x.v} f={x.f} />}</span><strong>{x.t}</strong><small>{x.s}</small></button>))}</div>
        <div className="proof-view"><div key={c} className="tab-body">{view[c] || <Loading label="Loading the result" lines={6} />}</div><Link to="/research" className="more">All evidence and studies <Icon name="arrow" size={15} /></Link></div>
      </div>
    </section>
  );
}

function Fold({ title, note, open, children }: { title: string; note: ReactNode; open?: boolean; children: ReactNode }) {
  return <details className="fold" open={open}><summary><h3>{title}</h3><span className="note">{note}</span></summary><div>{children}</div></details>;
}

/** The state of the running system, one expandable row per part. */
function System() {
  const health = useQuery('health', s => api.health({ signal: s }));
  const models = useQuery('models', s => api.models({ signal: s }));
  const meta = useQuery('metadata', s => api.metadata({ signal: s }));
  const reg = useQuery('phenomena', s => api.phenomena({ signal: s }));
  const runs = useQuery('runs:recent', s => api.runs({ limit: 6 }, { signal: s }), { cached: false });
  const sv = health.data?.services, u = models.data?.unified.evidence as { loso?: { rmse: number } } | undefined;
  const validated = reg.data?.phenomena.filter(p => p.status === 1).length;
  return (
    <section className="home-sec" aria-label="System">
      <div className="sec-head"><div><div className="eyebrow">System</div><h2>What is running, and what it cannot do</h2></div></div>
      <div className="folds">
        <Fold title="Service" note={health.data ? <Badge tone="ok">Online · {health.data.version}</Badge> : health.error ? <Badge tone="bad">Offline</Badge> : <Badge>Connecting</Badge>} open>
          <ul className="list">
            <li className="row between"><span>Live CFD solver</span>{sv?.cfd.available ? <Badge tone="ok">Available</Badge> : <Badge tone="warn">Not installed here</Badge>}</li>
            <li className="row between"><span>Run history</span><Badge tone={sv?.runs.storage === 'local' ? 'ok' : 'warn'}>{sv?.runs.storage === 'local' ? 'Stored on this machine' : 'Temporary'}</Badge></li>
            <li className="row between"><span>Largest SEM upload</span><span className="mono small">{sv ? `${(sv.uploads.max_bytes / 1048576).toFixed(1)} MB` : '–'}</span></li>
          </ul>
        </Fold>
        <Fold title="Models" note={`${Object.keys(MODEL_EVIDENCE).length + 1} models, evidence differs`}>
          <ul className="list">
            {Object.entries(MODEL_EVIDENCE).map(([k, e]) => <li key={k}><div className="row between"><strong>{MODEL_LABEL[k]}{meta.data?.default_model === k ? ' · default' : ''}</strong><EvidenceBadge level={e.level} /></div><div className="small muted">{e.note}{k === 'unified_laan' && u?.loso ? ` Held-out RMSE ${fmt(u.loso.rmse, 3)}.` : ''}</div></li>)}
            <li><div className="row between"><strong>Wettability GP · separate</strong><EvidenceBadge level="experimental" /></div><div className="small muted">{models.data?.wettability.training_data}</div></li>
          </ul>
        </Fold>
        <Fold title="Phenomena" note={reg.data ? `${validated} validated of ${reg.data.phenomena.length} tracked` : ''}>
          {reg.error && <ErrorBox error={reg.error} what="Registry" />}
          <ul className="list">{reg.data?.phenomena.map(p => <li key={p.key} className="row between"><span>{sci(p.label)}</span><EvidenceBadge level={levelFromStatus(p.status, p.key === 'cfd')} /></li>)}</ul>
          <Link className="btn sm" to="/phenomena">Explore phenomena</Link>
        </Fold>
        <Fold title="Recent runs" note={runs.data ? runs.data.length ? `latest ${ago(runs.data[0].created)}` : 'none yet' : ''}>
          {runs.error && <ErrorBox error={runs.error} what="Run history" />}
          {runs.data && !runs.data.length && <Empty>No runs yet on this server.</Empty>}
          {!!runs.data?.length && <ul className="list">{runs.data.map(r => <li key={r.id} className="row between"><span><Link className="mono" to={`/runs?open=${r.id}`}>{r.id}</Link> <span className="muted small">{r.kind}</span></span><span className="mono small">{summary(r)}</span><span className="faint xs">{ago(r.created)}</span></li>)}</ul>}
          <Link className="btn sm" to="/runs">All runs</Link>
        </Fold>
      </div>
      <Alert tone="warn" title="Limits to keep in mind"><ul>
        {models.data?.unified.limitations.map(l => <li key={l}>{sci(l)}</li>)}
        <li>The model does not take wettability as an input, so smooth hydrophobic plates are under-covered.</li>
        <li>Non-Newtonian fluids are refused for impact spreading unless the registry lists a model for them.</li>
      </ul></Alert>
    </section>
  );
}
