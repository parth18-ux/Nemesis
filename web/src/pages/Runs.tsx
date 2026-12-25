import { useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router';
import { api } from '../api/client';
import type { CurvePoint, DI3Prediction, DesignRow, ImpactIn, InverseRow, ModelKey, Prediction, RankRow, RecommendRow, Run, RunKind, SemResult, V21Prediction } from '../api/types';
import { intervalOf, withinDomain } from '../api/types';
import { XYChart } from '../charts/charts';
import { Alert, Badge, Empty, ErrorBox, KV, Loading, PageHead, Panel, Segmented } from '../components/ui';
import { MODEL_LABEL } from '../features/fluids';
import { saveImpact } from '../features/impact';
import { PredictionView } from '../features/PredictionView';
import { useQuery } from '../hooks/useApi';
import { download, fmt, sig, when } from '../utils/format';
import { JobBadge, JobView } from './Cfd';

const KIND: Record<RunKind, string> = { predict: 'Prediction', curve: 'Velocity curve', wettability: 'Wettability', compare: 'Model comparison', rank: 'Surface ranking', design: 'Design search', inverse: 'Spread to surface', recommend: 'Next experiment', sem: 'SEM measurement', cfd: 'Simulation' };
const num = (x: unknown) => typeof x === 'number' ? sig(x, 4) : String(x ?? '–');

/** One line that says what a run found. */
export function summary(r: Run): string {
  if (r.status !== 'done' || r.result == null) return r.status === 'failed' ? (r.error ?? 'failed').split('\n')[0] : '';
  switch (r.kind) {
    case 'predict': case 'wettability': case 'cfd': return `β_max ${fmt((r.result as Prediction).beta_max, 3)}`;
    case 'curve': return `${(r.result as CurvePoint[]).length} speeds`;
    case 'compare': return `${(r.result as unknown[]).length} models`;
    case 'rank': return `best ${(r.result as RankRow[])[0]?.surface}`;
    case 'inverse': { const b = (r.result as InverseRow[])[0]; return b?.reached ? `${b.surface} at ${fmt(b.V, 2)} m/s` : 'target not reached' }
    case 'design': { const b = (r.result as DesignRow[])[0]; return b ? `best ${b.depth_family}, ${fmt(b.spacing_um, 0)} µm` : '' }
    case 'recommend': return (r.result as RecommendRow[])[0]?.design ?? '';
    case 'sem': return `φ ${fmt((r.result as SemResult).phi, 3)}`;
  }
}
const modelOf = (r: Run) => r.kind === 'wettability' ? (r.result as DI3Prediction).model.name : MODEL_LABEL[String(r.params.model ?? 'baseline')] ?? '–';

export default function Runs() {
  const [q, setQ] = useSearchParams();
  const [kind, setKind] = useState<'' | RunKind>('');
  const health = useQuery('health', s => api.health({ signal: s }));
  const list = useQuery(`runs:${kind}`, s => api.runs({ kind: kind || undefined, limit: 200 }, { signal: s }), { cached: false });
  const id = q.get('open');
  const [sel, setSel] = useState<Run[]>([]);
  const comparable = (r: Run) => (r.kind === 'predict' || r.kind === 'wettability') && r.status === 'done';
  const open = (rid: string | null) => setQ(rid ? { open: rid } : {}, { replace: true });
  const store = health.data?.services?.runs;
  return (
    <>
      <PageHead eyebrow="Simulation and records" title="Run history" actions={<button className="btn sm" onClick={list.reload}>Refresh</button>}>
        Every prediction, measurement, search and simulation this server has stored, with the exact inputs that produced it.
      </PageHead>
      {store?.storage === 'ephemeral' && <div style={{ marginBottom: 16 }}><Alert tone="warn" title="History on this server is temporary">Runs live in temporary storage and disappear when the server restarts. Export anything you want to keep.</Alert></div>}
      <div className="stack">
        {id && <Opened id={id} onClose={() => open(null)} />}
        {sel.length > 1 && <CompareRuns runs={sel} onClear={() => setSel([])} />}
        <Panel title="Stored runs" sub="Tick two or more predictions to compare them" flush
          actions={<select className="input" aria-label="Run type" style={{ width: 'auto' }} value={kind} onChange={e => setKind(e.target.value as RunKind)}><option value="">All types</option>{Object.entries(KIND).map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select>}>
          {list.error && <div className="panel-b"><ErrorBox error={list.error} what="Run history" onRetry={list.reload} /></div>}
          {list.loading && !list.data && <div className="panel-b"><Loading lines={5} /></div>}
          {list.data && !list.data.length && <Empty>No runs stored yet. <Link to="/predict">Make a prediction</Link> and it will appear here.</Empty>}
          {!!list.data?.length && <div className="table-wrap" style={{ maxHeight: 560 }}><table className="tbl">
            <thead><tr><th><span className="sr-only">Compare</span></th><th>Run</th><th>Type</th><th>State</th><th>Outcome</th><th>When</th></tr></thead>
            <tbody>{list.data.map(r => <tr key={r.id} className={r.id === id ? 'sel' : undefined}>
              <td>{comparable(r) && <input type="checkbox" aria-label={`Compare run ${r.id}`} checked={sel.some(x => x.id === r.id)} onChange={e => setSel(s => e.target.checked ? [...s, r] : s.filter(x => x.id !== r.id))} />}</td>
              <td><button className="btn ghost sm mono" onClick={() => { open(r.id); window.scrollTo({ top: 0 }) }}>{r.id}</button></td><td>{KIND[r.kind]}</td>
              <td>{r.kind === 'cfd' ? <JobBadge status={r.status} /> : <Badge tone={r.status === 'done' ? 'ok' : 'bad'}>{r.status}</Badge>}</td><td className="mono">{summary(r)}</td><td>{when(r.created)}</td></tr>)}</tbody></table></div>}
        </Panel>
      </div>
    </>
  );
}

function CompareRuns({ runs, onClear }: { runs: Run[]; onClear: () => void }) {
  const keys = ['surface', 'theta_adv', 'V', 'D_mm', 'rho', 'mu', 'sigma'];
  const p = runs.map(r => r.result as Prediction);
  const differ = (vals: unknown[]) => new Set(vals.map(v => JSON.stringify(v))).size > 1;
  const row = (label: string, vals: string[]) => <tr key={label}><td>{label}</td>{vals.map((v, i) => <td key={i} className="num" style={differ(vals) ? { color: 'var(--accent-strong)', fontWeight: 500 } : undefined}>{v}</td>)}</tr>;
  return (
    <Panel title={`Comparing ${runs.length} runs`} sub="Rows that differ are highlighted" actions={<button className="btn sm" onClick={onClear}>Clear</button>} flush>
      <div className="table-wrap"><table className="tbl"><thead><tr><th />{runs.map(r => <th key={r.id} className="num">{r.id}</th>)}</tr></thead><tbody>
        {row('β_max', p.map(x => fmt(x.beta_max, 3)))}
        {row('90% interval', p.map(x => `${fmt(intervalOf(x).lower, 3)} to ${fmt(intervalOf(x).upper, 3)}`))}
        {row('Model', runs.map(modelOf))}
        {row('In domain', p.map(x => withinDomain(x) ? 'yes' : 'no'))}
        {keys.filter(k => runs.some(r => r.params[k] !== undefined)).map(k => row(k, runs.map(r => num(r.params[k]))))}
      </tbody></table></div>
    </Panel>
  );
}

function Opened({ id, onClose }: { id: string; onClose: () => void }) {
  const r = useQuery(`run:${id}`, s => api.run(id, { signal: s }), { cached: false });
  const [view, setView] = useState<'result' | 'raw'>('result');
  const nav = useNavigate();
  const active = r.data?.status === 'queued' || r.data?.status === 'running', reload = r.reload;
  useEffect(() => { if (!active) return; const t = setInterval(reload, 3000); return () => clearInterval(t) }, [active, reload]);
  if (r.error) return <Panel title={`Run ${id}`} actions={<button className="btn sm" onClick={onClose}>Close</button>}>
    {r.error.status === 404 ? <Alert tone="warn" title="This run is no longer stored">It may have expired with a server restart, or the link is wrong.</Alert> : <ErrorBox error={r.error} what="Loading the run" onRetry={r.reload} />}</Panel>;
  const d = r.data; if (!d || d.id !== id) return <Panel><Loading label="Loading run" /></Panel>;
  const reopen = () => { saveImpact(d.params as unknown as ImpactIn); sessionStorage.setItem('model', String(d.params.model ?? 'baseline')); nav('/predict') };
  return (
    <Panel title={`${KIND[d.kind]} ${d.id}`} sub={when(d.created)} actions={<>
      {d.kind === 'predict' && <button className="btn sm" onClick={reopen}>Open in prediction lab</button>}
      <button className="btn sm" onClick={() => download(`run_${d.id}.json`, JSON.stringify(d, null, 2), 'application/json')}>Export JSON</button>
      <button className="btn sm ghost" onClick={onClose}>Close</button></>}>
      <div className="stack">
        <Segmented label="View" value={view} onChange={setView} options={[['result', 'Result'], ['raw', 'Raw record']]} />
        {view === 'raw' ? <pre className="code">{JSON.stringify(d, null, 2)}</pre> : <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 320px), 1fr))' }}>
          <div><h3 className="small muted">Inputs</h3><KV rows={Object.entries(d.params).map(([k, v]) => [k, typeof v === 'object' ? JSON.stringify(v) : num(v)])} /></div>
          <div style={{ minWidth: 0 }}><Body run={d} /></div>
        </div>}
      </div>
    </Panel>
  );
}

function Body({ run: r }: { run: Run }) {
  if (r.kind === 'cfd') return <JobView job={r} />;
  if (r.status === 'failed') return <Alert tone="bad" title="Run failed"><pre className="code">{r.error}</pre></Alert>;
  const table = (head: string[], rows: string[][]) => <div className="table-wrap" style={{ maxHeight: 380 }}><table className="tbl"><thead><tr>{head.map(h => <th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((x, i) => <tr key={i}>{x.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody></table></div>;
  const iv = (x: { lower: number; upper: number }) => `${fmt(x.lower, 3)} to ${fmt(x.upper, 3)}`;
  switch (r.kind) {
    case 'predict': return <PredictionView p={r.result as Prediction} modelKey={(r.params.model as ModelKey) ?? 'baseline'} />;
    case 'wettability': return <PredictionView p={r.result as DI3Prediction} modelKey="wettability" />;
    case 'curve': { const c = r.result as CurvePoint[]; return <XYChart ariaLabel="Stored velocity curve" xLabel="V (m/s)" yLabel="β_max" bands={[{ id: 'b', points: c.map(x => [x.V, x.lower, x.upper]) }]} lines={[{ id: 'l', points: c.map(x => [x.V, x.beta_max]) }]} /> }
    case 'compare': return table(['Model', 'β_max', '90% interval'], (r.result as (V21Prediction & { model: string })[]).map(x => [MODEL_LABEL[x.model] ?? x.model, fmt(x.beta_max, 3), iv(intervalOf(x))]));
    case 'rank': return table(['Surface', 'β_max', '90% interval'], (r.result as RankRow[]).map(x => [x.surface, fmt(x.beta_max, 3), iv(x.interval90)]));
    case 'inverse': return table(['Surface', 'V m/s', 'β_max', 'Target'], (r.result as InverseRow[]).map(x => [x.surface, fmt(x.V, 3), fmt(x.beta_max, 3), x.reached ? 'reached' : 'closest']));
    case 'design': return table(['Family', 'Spacing µm', 'β per fluid', 'Status'], (r.result as DesignRow[]).map(x => [x.depth_family, fmt(x.spacing_um, 0), x.beta_per_fluid.map(b => fmt(b, 2)).join(' / '), x.note]));
    case 'recommend': return table(['Design', 'Variance reduction', 'Per cost'], (r.result as RecommendRow[]).map(x => [x.design, `${fmt(x.variance_reduction_pct, 1)}%`, fmt(x.per_cost, 1)]));
    case 'sem': { const x = r.result as SemResult; return <div className="stack"><KV rows={[['φ', `${fmt(x.phi, 3)} ± ${fmt(x.phi_sd, 3)}`], ['Pixel size', `${fmt(x.um_per_px, 4)} µm/px`], ['Pitch', x.pitch_um === null ? 'not measured' : `${fmt(x.pitch_um, 1)} µm`], ['Track width', x.width_um === null ? 'not measured' : `${fmt(x.width_um, 1)} µm`]]} /><Alert tone="warn">{x.warning}</Alert></div> }
  }
}
