import { useState } from 'react';
import { api } from '../api/client';
import type { Phenomenon, RegistryDataset, RouteResponse } from '../api/types';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, KV, levelFromStatus, Loading, PageHead, Panel, SelectField } from '../components/ui';
import { useAction, useQuery } from '../hooks/useApi';

const RHEOLOGY = [['newtonian', 'Newtonian'], ['shear_thinning', 'Shear thinning'], ['shear_thickening', 'Shear thickening'],
  ['discontinuous_thickening', 'Discontinuous shear thickening'], ['viscoelastic', 'Viscoelastic'], ['yield_stress', 'Yield stress']] as const;
export const rheo = (r: string) => RHEOLOGY.find(x => x[0] === r)?.[1] ?? r;
const LEVEL_TONE = ['', 'var(--ok)', 'var(--info)', 'var(--warn)', 'var(--warn)', 'var(--fg-faint)'];

export function LevelChip({ status, text }: { status: number; text: string }) {
  return <span className="row" style={{ gap: 6 }}><span className="level" style={{ color: LEVEL_TONE[status], border: `1px solid ${LEVEL_TONE[status]}` }}>{status}</span><span className="small">{text}</span></span>;
}

export default function Phenomena() {
  const q = useQuery('phenomena', s => api.phenomena({ signal: s }));
  const [sel, setSel] = useState<string | null>(null);
  const [filter, setFilter] = useState('');
  const list = (q.data?.phenomena ?? []).filter(p => !filter || String(p.status) === filter);
  const cur = q.data?.phenomena.find(p => p.key === sel) ?? list[0];
  return (
    <>
      <PageHead eyebrow="Data and evidence" title="Phenomena explorer">
        The research registry: which droplet phenomena have a model, what data stands behind it, how far it has been validated, and what it cannot do.
        The router below shows exactly why the system accepts or refuses a request; it never falls back to a model for another fluid class.
      </PageHead>
      {q.error && <ErrorBox error={q.error} what="Registry" onRetry={q.reload} />}
      {q.loading && <Loading label="Loading the registry" lines={6} />}
      {q.data && <div className="stack">
        <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))' }}>
          {Object.entries(q.data.status_levels).map(([k, t]) => <button key={k} className="tile" aria-pressed={filter === k} style={{ textAlign: 'left', cursor: 'pointer', font: 'inherit', borderColor: filter === k ? 'var(--accent)' : undefined }} onClick={() => setFilter(f => f === k ? '' : k)}>
            <LevelChip status={+k} text={t} /><div className="xs faint" style={{ marginTop: 6 }}>{q.data!.phenomena.filter(p => String(p.status) === k).length} phenomena</div></button>)}
        </div>
        <div className="split" style={{ gridTemplateColumns: 'minmax(260px, 340px) minmax(0, 1fr)' }}>
          <Panel title="Phenomena" sub={filter ? `level ${filter} only` : 'all'} flush>
            <ul className="list" role="listbox" aria-label="Phenomena">{list.map(p => (
              <li key={p.key} style={{ padding: 0 }}><button className="btn ghost" role="option" aria-selected={cur?.key === p.key} onClick={() => setSel(p.key)}
                style={{ width: '100%', justifyContent: 'space-between', borderRadius: 0, minHeight: 44, whiteSpace: 'normal', textAlign: 'left', background: cur?.key === p.key ? 'var(--accent-soft)' : undefined }}>
                <span>{p.label}</span><span className="level" style={{ color: LEVEL_TONE[p.status], border: `1px solid ${LEVEL_TONE[p.status]}`, flex: 'none' }}>{p.status}</span></button></li>
            ))}{!list.length && <Empty>None at this level.</Empty>}</ul>
          </Panel>
          <div className="stack">
            {cur && <Detail p={cur} datasets={q.data.datasets} />}
            <Router phenomena={q.data.phenomena} initial={cur?.key} />
          </div>
        </div>
      </div>}
    </>
  );
}

function Detail({ p, datasets }: { p: Phenomenon; datasets: Record<string, RegistryDataset> }) {
  const sim = p.data.length > 0 && p.data.every(k => datasets[k]?.kind === 'simulated');
  return (
    <Panel title={p.label} actions={<EvidenceBadge level={levelFromStatus(p.status, sim)} />}>
      <div className="stack">
        <LevelChip status={p.status} text={`Level ${p.status}: ${p.status_text}`} />
        <KV rows={[['Model', p.model ?? 'none'], ['Rheology covered', p.rheology.length ? p.rheology.map(rheo).join(', ') : 'none'],
          ['Inputs needed', (p.needs ?? []).join(', ') || '–']]} />
        <Alert tone={p.status <= 2 ? 'info' : 'warn'} title="Limits"><p>{p.limits}</p></Alert>
        <div><h4 className="small muted">Datasets</h4>
          {p.data.length ? <ul className="list">{p.data.map(k => { const d = datasets[k]; return <li key={k} style={{ padding: '8px 0' }}>{d ? <><div className="row"><Badge tone={d.kind === 'simulated' ? 'sim' : 'ok'}>{d.kind}</Badge><strong className="small">{d.ref}</strong></div><div className="xs faint">{d.fluids} · {d.surfaces}</div></> : k}</li> })}</ul> : <p className="small muted">None.</p>}</div>
        <div><h4 className="small muted">Evidence files</h4>
          <ul className="reason-list">{p.evidence.map(e => <li key={e}><code>{e}</code></li>)}{!p.evidence.length && <li>none</li>}</ul></div>
      </div>
    </Panel>
  );
}

function Router({ phenomena, initial }: { phenomena: Phenomenon[]; initial?: string }) {
  const [ph, setPh] = useState(initial ?? 'spreading'); const [rh, setRh] = useState('newtonian');
  const r = useAction((signal, a: string, b: string) => api.route(a, b, { signal }));
  const x: RouteResponse | undefined = r.data;
  return (
    <Panel title="Will the system answer this?" sub="GET /api/route">
      <form className="fields two" onSubmit={e => { e.preventDefault(); r.run(ph, rh) }}>
        <SelectField label="Phenomenon" value={ph} onChange={setPh}>{phenomena.map(p => <option key={p.key} value={p.key}>{p.label}</option>)}</SelectField>
        <SelectField label="Fluid behaviour" value={rh} onChange={setRh}>{RHEOLOGY.map(([k, t]) => <option key={k} value={k}>{t}</option>)}</SelectField>
        <button className="btn primary" disabled={r.busy} style={{ gridColumn: '1 / -1' }}>{r.busy ? 'Checking' : 'Check'}</button>
      </form>
      {r.error && <div style={{ marginTop: 12 }}><ErrorBox error={r.error} what="Routing" /></div>}
      {x && <div style={{ marginTop: 12 }}>{x.ok
        ? <Alert tone={x.status === 1 ? 'ok' : 'warn'} title={`Accepted: ${x.model}`}><p>{x.status_text}{x.simulated_only ? ', simulated data only' : ''}. {x.limits}</p></Alert>
        : <Alert tone="bad" title="Refused"><p>{x.reason}</p></Alert>}</div>}
    </Panel>
  );
}
