import { Link } from 'react-router';
import { api } from '../api/client';
import type { DatasetName } from '../api/types';
import { NAV } from '../app/nav';
import { Icon } from '../components/Icon';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, levelFromStatus, Loading, PageHead, Panel, Provenance, Stat } from '../components/ui';
import { MODEL_EVIDENCE, MODEL_LABEL } from '../features/fluids';
import { useQuery } from '../hooks/useApi';
import { ago, fmt, pct, sci } from '../utils/format';
import { summary } from './Runs';

const TOOLS = ['/predict', '/compare', '/design', '/sem', '/data', '/research'];

export default function Overview() {
  const health = useQuery('health', s => api.health({ signal: s }));
  const models = useQuery('models', s => api.models({ signal: s }));
  const meta = useQuery('metadata', s => api.metadata({ signal: s }));
  const reg = useQuery('phenomena', s => api.phenomena({ signal: s }));
  const sets = useQuery('datasets', s => api.datasets({ signal: s }));
  const bench = useQuery('result:benchmark', s => api.result<{ metrics: { model: string; loso_rmse: number; nominal_coverage: number }[]; selected: string }>('benchmark', { signal: s }));
  const runs = useQuery('runs:recent', s => api.runs({ limit: 6 }, { signal: s }), { cached: false });
  const sv = health.data?.services, base = bench.data?.metrics.find(m => m.model === bench.data!.selected);
  const refh = meta.data?.release.candidates[meta.data.release.selected]?.refh;
  const u = models.data?.unified.evidence as { loso?: { rmse: number } } | undefined;
  const items = NAV.flatMap(g => g.items);
  return (
    <>
      <PageHead eyebrow="Droplet Intelligence 3.0" title="How far will a drop spread on a surface nobody has tested?"
        actions={<Link className="btn primary" to="/predict">Open the prediction lab</Link>}>
        Nemesis predicts the maximum spreading ratio β<sub>max</sub> = D<sub>max</sub>/D₀ of a drop hitting a laser textured surface it has never seen,
        and says how far each number can be trusted.
      </PageHead>
      {health.error && <div style={{ marginBottom: 16 }}><ErrorBox error={health.error} what="Connecting to the API" onRetry={health.reload} /></div>}
      <div className="hero-panel">
        <img src="/sem/D200_43.jpg" alt="Scanning electron micrograph of laser textured aluminium, surface D200, at 43 times magnification" />
        <div className="hero-stats">
          <Stat k="Error on unseen surfaces" v={base ? fmt(base.loso_rmse, 3) : '…'} s="RMSE in β units, baseline model, each surface held out in turn" />
          <Stat k="Error on the smooth plate" v={refh ? fmt(refh.rmse, 3) : '…'} s="RMSE on REF-H, a plate never used in training" />
          <Stat k="Smooth plate inside the 90% interval" v={refh ? pct(refh.coverage, 0) : '…'} s="Well short of 90%: this is where the model stops working" />
        </div>
      </div>
      {(bench.error || meta.error) && <ErrorBox error={bench.error ?? meta.error} what="Loading results" />}
      <div style={{ margin: '8px 0 24px' }}><Provenance><code>/api/results/benchmark</code><code>/api/metadata</code><Link to="/research">See the evidence</Link></Provenance></div>

      <h2 className="sec">Tools</h2>
      <div className="grid g3">{TOOLS.map(t => { const i = items.find(x => x.to === t)!; return <Link key={t} to={t} className="tile"><h3><Icon name={i.icon} />{i.label}</h3><p>{i.blurb}</p></Link> })}</div>

      <div className="grid g2" style={{ marginTop: 24, alignItems: 'start' }}>
        <div className="stack">
        <Panel title="Service status" sub="GET /api/health" flush>
          {health.loading && <div className="panel-b"><Loading label="Waking the server" lines={4} /></div>}
          {health.data && <ul className="list">
            <li className="row between"><span>API and prediction models</span><Badge tone="ok">Online · {health.data.version}</Badge></li>
            <li className="row between"><span>Live CFD solver</span>{sv?.cfd.available ? <Badge tone="ok">Available</Badge> : <Badge tone="warn">Not installed here</Badge>}</li>
            <li className="row between"><span>Run history</span><Badge tone={sv?.runs.storage === 'local' ? 'ok' : 'warn'}>{sv?.runs.storage === 'local' ? 'Stored on this machine' : 'Temporary'}</Badge></li>
            <li className="row between"><span>Largest SEM upload</span><span className="mono small">{sv ? `${(sv.uploads.max_bytes / 1048576).toFixed(1)} MB` : '–'}</span></li>
          </ul>}
        </Panel>
        <Panel title="Models" sub="Evidence differs between models" flush>
          <ul className="list">
            {Object.entries(MODEL_EVIDENCE).map(([k, e]) => <li key={k}><div className="row between"><strong className="small">{MODEL_LABEL[k]}{meta.data?.default_model === k ? ' · default' : ''}</strong><EvidenceBadge level={e.level} /></div><div className="xs muted">{e.note}{k === 'unified_laan' && u?.loso ? ` Held-out RMSE ${fmt(u.loso.rmse, 3)}.` : ''}</div></li>)}
            <li><div className="row between"><strong className="small">Wettability GP · separate</strong><EvidenceBadge level="experimental" /></div><div className="xs muted">{models.data?.wettability.training_data}</div></li>
          </ul>
        </Panel>
        </div>
        <div className="stack">
        <Panel title="Recent runs" actions={<Link className="btn sm" to="/runs">All runs</Link>} flush>
          {runs.loading && !runs.data && <div className="panel-b"><Loading lines={4} /></div>}
          {runs.error && <div className="panel-b"><ErrorBox error={runs.error} what="Run history" /></div>}
          {runs.data && !runs.data.length && <Empty>No runs yet on this server.</Empty>}
          {!!runs.data?.length && <ul className="list">{runs.data.map(r => <li key={r.id} className="row between"><span><Link className="mono" to={`/runs?open=${r.id}`}>{r.id}</Link> <span className="muted small">{r.kind}</span></span><span className="mono small">{summary(r)}</span><span className="faint xs">{ago(r.created)}</span></li>)}</ul>}
        </Panel>
          <Panel title="Supported phenomena" actions={<Link className="btn sm" to="/phenomena">Explore</Link>} flush>
            {reg.loading && <div className="panel-b"><Loading lines={5} /></div>}{reg.error && <div className="panel-b"><ErrorBox error={reg.error} what="Registry" /></div>}
            <ul className="list">{reg.data?.phenomena.map(p => <li key={p.key} className="row between" style={{ padding: '8px 16px' }}><span className="small">{sci(p.label)}</span><EvidenceBadge level={levelFromStatus(p.status, p.key === 'cfd')} /></li>)}</ul>
          </Panel>
          <Panel title="Datasets" actions={<Link className="btn sm" to="/data">Explore</Link>} flush>
            {sets.loading && <div className="panel-b"><Loading lines={3} /></div>}{sets.error && <div className="panel-b"><ErrorBox error={sets.error} what="Datasets" /></div>}
            <ul className="list">{sets.data && (Object.keys(sets.data) as DatasetName[]).map(k => { const d = sets.data![k]; return <li key={k}><div className="row between"><Badge tone={d.kind === 'measured' ? 'ok' : d.kind === 'simulated' ? 'sim' : 'info'}>{d.kind}</Badge><span className="mono small">{d.n_rows.toLocaleString('en-GB')} rows</span></div><div className="xs muted" style={{ marginTop: 4 }}>{d.source}</div></li> })}</ul>
          </Panel>
        </div>
      </div>
      <div style={{ marginTop: 24 }}>
        <Alert tone="warn" title="Limits to keep in mind"><ul>
          {models.data?.unified.limitations.map(l => <li key={l}>{sci(l)}</li>)}
          <li>The model does not take wettability as an input, so smooth hydrophobic plates are under-covered.</li>
          <li>Non-Newtonian fluids are refused for impact spreading unless the registry lists a model for them.</li>
        </ul></Alert>
      </div>
    </>
  );
}
