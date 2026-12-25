import { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { api } from '../api/client';
import type { DesignRow, RankRow, RecommendRow } from '../api/types';
import { IntervalRows, Legend, XYChart } from '../charts/charts';
import { Alert, Badge, Empty, ErrorBox, Loading, NumberField, PageHead, Panel, Provenance, RunLink, Segmented, Tabs } from '../components/ui';
import { toSI } from '../features/fluids';
import { FluidFields, impactErrors, useImpact, useReference } from '../features/impact';
import { ReliabilityBadge } from '../features/PredictionView';
import { useAction } from '../hooks/useApi';
import { fmt, pct, sci, sig } from '../utils/format';

type Obj = 'max' | 'min' | 'target';
type Tab = 'rank' | 'inverse' | 'design' | 'recommend' | 'catalogue';

export default function Design() {
  const [q, setQ] = useSearchParams(); const t = q.get('tab') as Tab;
  const tab: Tab = ['rank', 'inverse', 'design', 'recommend', 'catalogue'].includes(t) ? t : 'rank', setTab = (tab: Tab) => setQ({ tab }, { replace: true });
  return (
    <>
      <PageHead eyebrow="Surfaces" title="Surface engineering and design">
        Rankings, designs and recommendations use the DI3 unified model on the API; the spread to surface search uses the frozen baseline. Measured surfaces use plateau fractions measured from SEM; unmade designs
        interpolate φ between measured surfaces of the same depth family and are labelled as such. Nothing unmade is experimentally validated.
      </PageHead>
      <Tabs label="Design tools" value={tab} onChange={setTab} options={[['rank', 'Rank measured surfaces'], ['inverse', 'Spread to surface'], ['design', 'Design across fluids'], ['recommend', 'Next experiment'], ['catalogue', 'Surface catalogue']]} />
      {tab === 'rank' && <Rank />}
      {tab === 'inverse' && <Inverse />}
      {tab === 'design' && <DesignSearch />}
      {tab === 'recommend' && <Recommend />}
      {tab === 'catalogue' && <Catalogue />}
    </>
  );
}

function Objective({ obj, setObj, target, setTarget }: { obj: Obj; setObj: (o: Obj) => void; target: number; setTarget: (t: number) => void }) {
  return (
    <fieldset className="fields"><legend>Objective</legend>
      <Segmented label="Objective" value={obj} onChange={setObj} options={[['max', 'Maximise β'], ['min', 'Minimise β'], ['target', 'Hit a target']]} />
      {obj === 'target' && <NumberField label="Target βmax" unit="0 to 10" value={target} step={0.05} onChange={setTarget} />}
    </fieldset>
  );
}

const targetError = (obj: Obj, t: number) => obj === 'target' && !(t > 0 && t <= 10) ? ['target βmax must be above 0 and at most 10'] : [];

function Rank() {
  const { fluids } = useReference();
  const [s, set] = useImpact();
  const [obj, setObj] = useState<Obj>('max'); const [target, setTarget] = useState(2.4);
  const r = useAction((signal, b: Parameters<typeof api.rank>[0]) => api.rank(b, { signal }));
  const errors = [...impactErrors({ ...s, surface: 'D200' }, 'unified_laan'), ...targetError(obj, target)];
  const submit = (e: React.FormEvent) => { e.preventDefault(); if (!errors.length && !r.busy) r.run({ D_mm: s.D_mm, V: s.V, ...toSI(s), objective: obj, target: obj === 'target' ? target : 0 }) };
  const rows: RankRow[] = r.data ?? [];
  return (
    <div className="split">
      <form className="panel" onSubmit={submit}><div className="panel-b stack">
        <Objective obj={obj} setObj={setObj} target={target} setTarget={setTarget} />
        <FluidFields s={s} set={set} fluids={fluids} />
        <div className="fields two">
          <NumberField label="V" unit="m/s" value={s.V} onChange={V => set({ V })} />
          <NumberField label="D₀" unit="mm" value={s.D_mm} onChange={D_mm => set({ D_mm })} />
        </div>
        {errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
        <button className="btn primary block" disabled={!!errors.length || r.busy}>{r.busy ? <><span className="spinner" />Ranking</> : 'Rank all measured surfaces'}</button>
      </div></form>
      <Panel title="Measured surfaces, ranked" sub="POST /api/rank · best first">
        {r.error && <ErrorBox error={r.error} what="Ranking" />}
        {!r.data && !r.busy && !r.error && <Empty>Pick an objective and a fluid, then rank.</Empty>}
        {r.busy && !r.data && <Loading lines={6} />}
        {rows.length > 0 && <div className="stack" style={{ opacity: r.busy ? .55 : 1 }}>
          <IntervalRows ariaLabel="Surfaces ranked by predicted beta max" xLabel="βmax (90% interval)"
            rows={rows.map((x, i) => ({ label: `${i + 1}. ${x.surface}`, value: x.beta_max, lo: x.interval90.lower, hi: x.interval90.upper, tone: x.reliability === 'within_validated_domain' ? 'var(--accent)' : 'var(--warn)' }))}
            refLine={r.args?.[0].objective === 'target' ? { x: r.args[0].target, label: 'target' } : undefined} />
          <Legend items={[{ label: 'Within validated domain', color: 'var(--accent)' }, { label: 'Outside validated domain', color: 'var(--warn)' }]} />
          <p className="xs faint" style={{ margin: 0 }}>Neighbouring surfaces often overlap within their intervals: the order between them is not a measured difference.</p>
          <RunLink id={r.runId} />
        </div>}
      </Panel>
    </div>
  );
}

function Inverse() {
  const { fluids, release } = useReference();
  const [s, set] = useImpact();
  const [target, setTarget] = useState(2.4); const [refh, setRefh] = useState(false);
  const r = useAction((signal, b: Parameters<typeof api.inverse>[0]) => api.inverse(b, { signal }));
  const errors = [...impactErrors({ ...s, surface: 'D200', V: 1 }, 'baseline'), ...(target > 1 && target <= 10 ? [] : ['target βmax must be above 1 and at most 10'])];
  const rows = r.data ?? [], best = rows[0], hit = rows.filter(x => x.reached);
  return (
    <div className="split">
      <form className="panel" onSubmit={e => { e.preventDefault(); if (!errors.length && !r.busy) r.run({ D_mm: s.D_mm, ...toSI(s), target, include_refh: refh }) }}><div className="panel-b stack">
        <p className="small muted" style={{ margin: 0 }}>Set the spreading you want. The API scans every measured surface over the measured speed range and returns the speed at which each one reaches it.</p>
        <NumberField label="Target βmax" unit="above 1" value={target} step={0.05} onChange={setTarget} />
        <FluidFields s={s} set={set} fluids={fluids} />
        <NumberField label="D₀" unit="mm" value={s.D_mm} onChange={D_mm => set({ D_mm })} />
        <label className="check"><input type="checkbox" checked={refh} onChange={e => setRefh(e.target.checked)} /><span>Include the smooth plate REF-H (its interval under-covers)</span></label>
        {errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
        <button className="btn primary block" disabled={!!errors.length || r.busy}>{r.busy ? <><span className="spinner" />Searching</> : 'Find surface and speed'}</button>
      </div></form>
      <Panel title="Surfaces that reach the target" sub="POST /api/inverse · narrowest interval first" flush>
        {r.error && <div className="panel-b"><ErrorBox error={r.error} what="Search" /></div>}
        {!r.data && !r.busy && !r.error && <Empty>Choose a target and a fluid, then search.</Empty>}
        {r.busy && !r.data && <div className="panel-b"><Loading lines={6} /></div>}
        {best && <div style={{ opacity: r.busy ? .55 : 1 }}>
          <div className="panel-b">{hit.length
            ? <Alert tone="ok" title={`${best.surface} at ${fmt(best.V, 2)} m/s`}><p>Predicted βmax {fmt(best.beta_max, 3)}, 90% interval {fmt(best.interval.lower, 3)} to {fmt(best.interval.upper, 3)}. {hit.length} of {rows.length} surfaces reach the target.</p></Alert>
            : <Alert tone="warn" title="No measured surface reaches this target">Inside the measured speed range{release ? ` (${sig(release.support.V[0])} to ${sig(release.support.V[1])} m/s)` : ''}. The rows below are the closest each surface gets.</Alert>}</div>
          <div className="table-wrap"><table className="tbl"><thead><tr><th>Surface</th><th className="num">V m/s</th><th className="num">βmax</th><th className="num">90% interval</th><th>Target</th><th>Reliability</th></tr></thead>
            <tbody>{rows.map(x => <tr key={x.surface}><td>{x.surface}</td><td className="num">{fmt(x.V, 3)}</td><td className="num">{fmt(x.beta_max, 3)}</td><td className="num">{fmt(x.interval.lower, 3)} to {fmt(x.interval.upper, 3)}</td>
              <td>{x.reached ? <Badge tone="ok">Reached</Badge> : <Badge tone="muted">Closest</Badge>}</td><td title={x.reliability.reasons.join('; ')}><ReliabilityBadge p={x} /></td></tr>)}</tbody></table></div>
          <div className="panel-b"><RunLink id={r.runId} /></div>
        </div>}
      </Panel>
    </div>
  );
}

interface F { key: number; rho: number; mu_mPas: number; sigma_mNm: number }

function DesignSearch() {
  const { fluids } = useReference();
  const [list, setList] = useState<F[]>([]);
  const [V, setV] = useState(1.2); const [D, setD] = useState(2.4); const [robust, setRobust] = useState(true);
  const [obj, setObj] = useState<Obj>('min'); const [target, setTarget] = useState(2);
  const [show, setShow] = useState<'all' | 'fabricated'>('all');
  const d = useAction((signal, b: Parameters<typeof api.design>[0]) => api.design(b, { signal }));
  const chosen = list.length ? list : fluids.slice(0, 1).map((f, i) => ({ ...f, key: i }));
  const errors = [...targetError(obj, target), ...(chosen.length ? [] : ['add at least one fluid']), ...(chosen.length > 10 ? ['at most 10 fluids'] : []),
    ...(V > 0 && V <= 20 ? [] : ['V must be above 0 and at most 20 m/s']), ...(D > 0 && D <= 20 ? [] : ['D₀ must be above 0 and at most 20 mm'])];
  const submit = (e: React.FormEvent) => { e.preventDefault(); if (!errors.length && !d.busy) d.run({ fluids: chosen.map(f => toSI(f)), V, D_mm: D, objective: obj, target: obj === 'target' ? target : 0, robust }) };
  const rows: DesignRow[] = (d.data ?? []).filter(x => show === 'all' || x.note === 'fabricated spacing');
  const best = rows[0], q = d.args?.[0];
  return (
    <div className="split">
      <form className="panel" onSubmit={submit}><div className="panel-b stack">
        <Objective obj={obj} setObj={setObj} target={target} setTarget={setTarget} />
        <label className="check"><input type="checkbox" checked={robust} onChange={e => setRobust(e.target.checked)} />
          <span><strong>Robust</strong>: score each design by its worst fluid (otherwise by the mean over fluids).</span></label>
        <fieldset className="fields"><legend>Fluids ({chosen.length} of max 10)</legend>
          <div className="row">{fluids.map(f => <button type="button" key={f.key} className="btn sm" aria-pressed={list.some(x => x.rho === f.rho && x.mu_mPas === f.mu_mPas)}
            onClick={() => setList(l => l.some(x => x.rho === f.rho && x.mu_mPas === f.mu_mPas) ? l.filter(x => !(x.rho === f.rho && x.mu_mPas === f.mu_mPas)) : [...l, { ...f, key: Date.now() }])}>
            {list.some(x => x.rho === f.rho && x.mu_mPas === f.mu_mPas) ? '✓ ' : '+ '}{f.label}</button>)}</div>
          {!list.length && <div className="hint xs faint">No fluid chosen: water is used.</div>}
          <details className="disclosure"><summary>Add a custom fluid</summary><CustomFluid onAdd={f => setList(l => [...l, f])} /></details>
          {list.filter(f => !fluids.some(x => x.rho === f.rho && x.mu_mPas === f.mu_mPas)).map(f => (
            <div key={f.key} className="row between xs mono"><span>ρ {sig(f.rho)} · μ {sig(f.mu_mPas)} mPa·s · σ {sig(f.sigma_mNm)} mN/m</span><button type="button" className="btn ghost sm" onClick={() => setList(l => l.filter(x => x.key !== f.key))}>Remove</button></div>
          ))}
        </fieldset>
        <div className="fields two"><NumberField label="V" unit="m/s" value={V} onChange={setV} /><NumberField label="D₀" unit="mm" value={D} onChange={setD} /></div>
        {errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
        <button className="btn primary block" disabled={!!errors.length || d.busy}>{d.busy ? <><span className="spinner" />Searching designs</> : 'Search designs'}</button>
      </div></form>
      <div className="stack">
        <Panel title="Design candidates" sub="POST /api/design · spacings across both depth families, best score first"
          actions={d.data && <Segmented label="Filter" value={show} onChange={setShow} options={[['all', 'All'], ['fabricated', 'Fabricated only']]} />}>
          {d.error && <ErrorBox error={d.error} what="Design search" />}
          {!d.data && !d.busy && !d.error && <Empty>Choose fluids and an objective, then search.</Empty>}
          {d.busy && !d.data && <Loading lines={6} />}
          {best && <div className="stack" style={{ opacity: d.busy ? .55 : 1 }}>
            <Alert tone={best.note === 'fabricated spacing' ? 'ok' : 'warn'} title={`Best: ${best.depth_family} family (${best.depth_um} µm deep), spacing ${fmt(best.spacing_um, 0)} µm`}>
              <p>{best.note === 'fabricated spacing' ? 'This spacing was fabricated and measured.' : 'Unmade design: its plateau fraction is interpolated, not measured. Predictions for it are not experimentally validated.'}
                {best.outside_validated_domain ? ' At least one fluid is outside the validated domain.' : ''}</p>
            </Alert>
            {/* the API scores β (min), −β (max) or |β − target| */}
            <XYChart ariaLabel="Design score against spacing for each depth family" xLabel="Spacing (µm, log scale)" yLabel={q?.objective === 'target' ? 'Largest distance to target βmax' : q?.robust ? 'Worst-fluid βmax' : 'Mean βmax'} logX height={260}
              lines={['D', 'S'].map((g, i) => ({ id: g, color: i ? 'var(--series-2)' : 'var(--accent)', points: (d.data ?? []).filter(x => x.depth_family === g).sort((a, b) => a.spacing_um - b.spacing_um).map(x => [x.spacing_um, x.score * (q?.objective === 'max' ? -1 : 1)] as [number, number]) }))}
              points={(d.data ?? []).filter(x => x.note === 'fabricated spacing').map(x => ({ x: x.spacing_um, y: x.score * (q?.objective === 'max' ? -1 : 1), r: 4, color: x.depth_family === 'D' ? 'var(--accent)' : 'var(--series-2)', label: 'fabricated' }))} />
            <Legend items={[{ label: 'D family, 25 µm', color: 'var(--accent)' }, { label: 'S family, 6 µm', color: 'var(--series-2)' }, { label: 'dots = fabricated spacings', color: 'var(--fg-muted)' }]} />
            <RunLink id={d.runId} />
          </div>}
        </Panel>
        {rows.length > 0 && <Panel title="All candidates" flush>
          <div className="table-wrap" style={{ maxHeight: 420 }}>
            <table className="tbl">
              <thead><tr><th className="num">#</th><th>Family</th><th className="num">Spacing µm</th><th className="num">φ</th><th className="num">β per fluid</th><th className="num">Mean width</th><th>Status</th></tr></thead>
              <tbody>{rows.map((x, i) => <tr key={x.depth_family + x.spacing_um}>
                <td className="num">{i + 1}</td><td>{x.depth_family} ({x.depth_um} µm)</td><td className="num">{fmt(x.spacing_um, 0)}</td><td className="num">{fmt(x.phi_interpolated, 3)}</td>
                <td className="num">{x.beta_per_fluid.map(b => fmt(b, 2)).join(' / ')}</td><td className="num">{fmt(x.mean_interval_width, 3)}</td>
                <td>{x.note === 'fabricated spacing' ? <Badge tone="ok">Fabricated</Badge> : <Badge tone="warn">Interpolated φ</Badge>} {x.outside_validated_domain && <Badge tone="bad">Outside domain</Badge>}</td>
              </tr>)}</tbody>
            </table>
          </div>
        </Panel>}
      </div>
    </div>
  );
}

function CustomFluid({ onAdd }: { onAdd: (f: F) => void }) {
  const [f, set] = useState({ rho: 1000, mu_mPas: 1, sigma_mNm: 72 });
  const ok = f.rho > 0 && f.rho <= 5000 && f.mu_mPas > 0 && f.mu_mPas <= 10000 && f.sigma_mNm > 0 && f.sigma_mNm <= 1000;
  return <div className="stack" style={{ gap: 8, marginTop: 8 }}>
    <div className="fields two">
      <NumberField label="ρ" unit="kg/m³" value={f.rho} onChange={rho => set({ ...f, rho })} />
      <NumberField label="μ" unit="mPa·s" value={f.mu_mPas} onChange={mu_mPas => set({ ...f, mu_mPas })} />
      <NumberField label="σ" unit="mN/m" value={f.sigma_mNm} onChange={sigma_mNm => set({ ...f, sigma_mNm })} />
    </div>
    <button type="button" className="btn sm" disabled={!ok} onClick={() => onAdd({ key: Date.now(), ...f })}>Add fluid</button>
  </div>;
}

function Recommend() {
  const [n, setN] = useState(5); const [costD, setCostD] = useState(1); const [costS, setCostS] = useState(1);
  const r = useAction((signal, b: Parameters<typeof api.recommend>[0]) => api.recommend(b, { signal }));
  const ok = n >= 1 && n <= 10 && costD > 0 && costS > 0;
  const rows: RecommendRow[] = r.data ?? [];
  return (
    <div className="split">
      <form className="panel" onSubmit={e => { e.preventDefault(); if (ok && !r.busy) r.run({ n, cost: { D: costD, S: costS } }) }}><div className="panel-b stack">
        <p className="small muted">Which new surface would teach the model most? For each candidate, the API computes how much running the standard 25 impact matrix
          (5 fluids × 5 speeds, D₀ 2.4 mm) on it would shrink the model's variance over all candidates (integrated variance reduction), per unit cost.</p>
        <NumberField label="How many suggestions" unit="1 to 10" value={n} step={1} onChange={setN} />
        <div className="fields two">
          <NumberField label="Relative cost, D family" unit="25 µm deep" value={costD} step={0.1} onChange={setCostD} />
          <NumberField label="Relative cost, S family" unit="6 µm deep" value={costS} step={0.1} onChange={setCostS} />
        </div>
        <button className="btn primary block" disabled={!ok || r.busy}>{r.busy ? <><span className="spinner" />Computing</> : 'Recommend experiments'}</button>
      </div></form>
      <Panel title="Recommended next surfaces" sub="POST /api/recommend">
        {r.error && <ErrorBox error={r.error} what="Recommendation" />}
        {!r.data && !r.busy && !r.error && <Empty>Set relative costs and ask for recommendations.</Empty>}
        {r.busy && !r.data && <Loading lines={5} />}
        {rows.length > 0 && <div className="stack">
          <ol className="list">{rows.map(x => <li key={x.design}><div className="row between"><strong>{sci(x.design)}</strong><Badge tone="warn">Unmade: φ {fmt(x.phi_interpolated, 3)} interpolated</Badge></div>
            <div className="small muted mono">variance reduction {fmt(x.variance_reduction_pct, 1)}% · per unit cost {fmt(x.per_cost, 1)}</div></li>)}</ol>
          <p className="xs faint" style={{ margin: 0 }}>Variance reduction says where the model is least certain, not where spreading is best. Hyperparameters are fixed at the exported values.</p>
          <RunLink id={r.runId} />
        </div>}
      </Panel>
    </div>
  );
}

function Catalogue() {
  const { surf, release } = useReference();
  const [sel, setSel] = useState('D200');
  const names = useMemo(() => Object.keys(surf.data ?? {}), [surf.data]);
  const fam = (g: string) => names.filter(n => n.startsWith(g)).map(n => ({ n, sp: Number(n.slice(1)), ...surf.data![n] })).sort((a, b) => a.sp - b.sp);
  const x = surf.data?.[sel], g = release?.surfaces?.[sel];
  return (
    <div className="stack">
      {surf.error && <ErrorBox error={surf.error} what="Surfaces" onRetry={surf.reload} />}
      <div className="grid g2">
        <Panel title="Plateau fraction against spacing" sub="GET /api/surfaces · measured from SEM TIFFs (bars = ±1 SD over 9 settings)">
          {surf.loading && <Loading lines={4} />}
          {surf.data && <>
            <XYChart ariaLabel="Measured plateau fraction against track spacing" xLabel="Spacing (µm, log scale)" yLabel="φ (flat fraction)" logX height={260} yDomain={[0, 1]}
              lines={['D', 'S'].map((f, i) => ({ id: f, color: i ? 'var(--series-2)' : 'var(--accent)', points: fam(f).map(s => [s.sp, s.phi] as [number, number]) }))}
              points={['D', 'S'].flatMap((f, i) => fam(f).map(s => ({ x: s.sp, y: s.phi, lo: s.phi - s.phi_sd, hi: s.phi + s.phi_sd, r: s.n === sel ? 6 : 4, color: i ? 'var(--series-2)' : 'var(--accent)', label: s.n })))} />
            <Legend items={[{ label: 'D: 25 µm deep', color: 'var(--accent)' }, { label: 'S: 6 µm deep', color: 'var(--series-2)' }]} />
          </>}
        </Panel>
        <Panel title={`Surface ${sel}`} actions={<select className="input" aria-label="Surface" style={{ width: 'auto' }} value={sel} onChange={e => setSel(e.target.value)}>{names.map(n => <option key={n}>{n}</option>)}</select>}>
          <img src={`/sem/${sel}_43.jpg`} alt={`SEM image of ${sel} at 43 times magnification`} style={{ borderRadius: 6, border: '1px solid var(--line)', marginBottom: 12 }} loading="lazy" />
          {x && <div className="stack" style={{ gap: 6 }}>
            <div className="mono small">φ = {fmt(x.phi, 3)} ± {fmt(x.phi_sd, 3)} · depth {x.depth_um} µm</div>
            <div className="xs faint">{x.source}</div>
            {g && <div className="xs faint">v2.1 geometry descriptors: spacing {g.spacing} µm, depth {g.depth} µm, φ {fmt(g.phi, 3)}, texture volume {fmt(g.texvol, 2)} µm</div>}
            <div className="row"><Link className="btn sm" to="/predict" onClick={() => { const s = JSON.parse(sessionStorage.getItem('impact') ?? '{}'); sessionStorage.setItem('impact', JSON.stringify({ ...s, surface: sel })) }}>Predict on {sel}</Link>
              <Link className="btn sm ghost" to="/sem">Measure your own image</Link></div>
          </div>}
          <Provenance>SEM: Može et al. (2025) dataset images, 43×. {pct(1 - (x?.phi ?? 0), 0)} of the area is laser track.</Provenance>
        </Panel>
      </div>
    </div>
  );
}
