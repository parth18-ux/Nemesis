import { useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client';
import type { LeaderRow, Programme, Row } from '../api/types';
import { Bars } from '../charts/charts';
import { DataTable, type Col } from '../components/DataTable';
import { Icon } from '../components/Icon';
import { Badge, Commit, Copy, ErrorBox, KV, Loading, Num, PageHead, Panel, Provenance, Segmented, Stat } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { fmt, pct, sci } from '../utils/format';

type Target = LeaderRow['target']; type Sp = LeaderRow['split'];
const TARGET: [Target, string][] = [['beta', 'Spread βmax'], ['eta', 'Rebound efficiency'], ['tc', 'Contact time']];
const SPLIT: Record<Sp, string> = { LOSO: 'Unseen surface', LOFO: 'Unseen fluid', LOSFO: 'Both unseen' };
const SECTIONS = [['benchmarks', 'Benchmarks'], ['datasets', 'Datasets'], ['experiments', 'Experiments'], ['tests', 'Tests'], ['reproducibility', 'Reproducibility'], ['roadmap', 'Roadmap'], ['models', 'Model versions']];
const hash = (h: string | null | undefined) => h ? <span className="mono" title={h}>{h.slice(0, 10)}</span> : '–';

export default function Dashboard() {
  const pr = useQuery('programme', s => api.programme({ signal: s })), d = pr.data, runs = d?.tests?.suites ?? [], sum = (k: 'pass' | 'fail' | 'skip') => runs.reduce((a, s) => a + s[k], 0);
  return (
    <>
      <PageHead eyebrow="Laboratory 4" title="Research dashboard">
        The state of the whole programme, read from the repository's own result files: what was tried, on which data, how well it did, and what is still open.
      </PageHead>
      {pr.error && <ErrorBox error={pr.error} what="Research programme" onRetry={pr.reload} />}
      <div className="cells big">
        <Stat k="Experiments on record" v={d ? <Num v={d.experiments.length} d={0} /> : '…'} s={d && `${d.experiments.filter(e => e.config).length} model runs`} />
        <Stat k="Datasets" v={d ? <Num v={d.datasets.length} d={0} /> : '…'} s={d && `${d.datasets.filter(x => x.kind === 'experimental').length} experimental, ${d.datasets.filter(x => x.kind === 'digitised').length} digitised, ${d.datasets.filter(x => x.kind === 'simulated').length} simulated`} />
        <Stat k="Tests passing" v={d?.tests ? <Num v={sum('pass')} d={0} /> : '–'} s={d?.tests ? `${sum('fail')} failing, ${sum('skip')} skipped` : 'no saved test run'} />
        <Stat k="Reproducibility checks" v={d ? `${d.checks.filter(c => c.ok).length} / ${d.checks.length}` : '…'} s="hashes and metrics are recomputed by the server" />
        <Stat k="Platform version" v={d?.version ?? '…'} s={d?.head ? <>results at <Commit id={d.head} /></> : undefined} />
      </div>
      <nav className="chips sections" aria-label="Dashboard sections">{SECTIONS.map(([id, t]) => <a key={id} href={`#${id}`} onClick={e => { e.preventDefault(); document.getElementById(id)?.scrollIntoView() }}>{t}</a>)}</nav>
      <Board />
      {!d && !pr.error && <Panel><Loading label="Reading the programme" lines={8} /></Panel>}
      {d && <><Datasets d={d} /><Experiments d={d} />
        <div className="grid g2" style={{ alignItems: 'start' }}><Tests d={d} /><Checks d={d} /></div>
        <Roadmap d={d} /></>}
      <ModelsPanel />
    </>
  );
}

function Board() {
  const q = useQuery('leaderboard', s => api.leaderboard({ signal: s })), [t, setT] = useState<Target>('beta'), [sp, setSp] = useState<Sp>('LOSO');
  const all = q.data?.rows.filter(r => r.target === t) ?? [], splits = (Object.keys(SPLIT) as Sp[]).filter(s => all.some(r => r.split === s)), now = splits.includes(sp) ? sp : splits[0], rows = all.filter(r => r.split === now).sort((a, b) => a.rmse - b.rmse);
  const d = t === 'tc' ? 5 : 4;
  const cols: Col[] = [
    { key: 'label', label: 'Model', wrap: true, fmt: (v, r) => <>{String(v)}{r.deployed ? <> <Badge tone="accent" plain>deployed DI3</Badge></> : ''}<small className="sub-id">{r.model}</small></> },
    { key: 'group', label: 'Kind' }, { key: 'rmse', label: 'RMSE', num: true, fmt: v => fmt(v as number, d) }, { key: 'mae', label: 'MAE', num: true, fmt: v => fmt(v as number, d) }, { key: 'r2', label: 'R²', num: true, fmt: v => fmt(v as number, 3) },
    { key: 'worst_rmse', label: 'Worst group', num: true, fmt: v => fmt(v as number, d) }, { key: 'coverage90', label: 'In 90%', num: true, fmt: v => pct(v as number, 0) },
    ...(t === 'beta' && now === 'LOSO' ? [{ key: 'refh_rmse', label: 'Smooth plate', num: true, fmt: (v: Row[string]) => fmt(v as number, 4) }, { key: 'delta_ci95', label: 'Change vs baseline, 95% CI', num: true, fmt: (v: Row[string]) => { const c = v ? JSON.parse(String(v)) as number[] : null; return c ? `${fmt(c[0], 4)} to ${fmt(c[1], 4)}` : '–' } }] : []),
    { key: 'commit', label: 'Commit', fmt: v => <Commit id={v as string | null} /> },
  ];
  return (
    <Panel id="benchmarks" title="Benchmark leaderboard" sub={q.data ? `${q.data.citation} · 1,498 textured impacts · data ${q.data.dataset_sha256.slice(0, 10)}` : undefined} flush
      actions={<><Segmented label="Quantity" value={t} onChange={setT} options={TARGET} />{splits.length > 1 && <Segmented label="Split" value={now} onChange={setSp} options={splits.map(s => [s, SPLIT[s]])} />}</>}>
      {q.error && <div className="panel-b"><ErrorBox error={q.error} what="Leaderboard" onRetry={q.reload} /></div>}{q.loading && !q.data && <div className="panel-b"><Loading lines={6} /></div>}
      {rows.length > 0 && <><div className="panel-b"><Bars ariaLabel={`RMSE by model, ${SPLIT[now]}`} rows={rows.slice(0, 8).map((r, i) => ({ label: r.label.length > 30 ? `${r.label.slice(0, 29).trimEnd()}…` : r.label, value: r.rmse, highlight: i === 0, tone: r.deployed ? 'var(--electric)' : undefined }))} format={v => fmt(v, d)} />
        <p className="small muted">{t === 'tc' ? 'RMSE in seconds. Hardly better than the mean: contact time is mostly scatter between repeats.' : `The first eight of ${rows.length}. Small gaps at the top are not significant: read the confidence interval against the baseline.`} <Link to="/validation">See the predictions behind these numbers</Link></p></div>
        <DataTable key={t + now} rows={rows as unknown as Row[]} cols={cols} pageSize={10} caption="Benchmark leaderboard" /></>}
    </Panel>
  );
}

function Datasets({ d }: { d: Programme }) {
  return (
    <Panel id="datasets" title="Dataset register" sub="Measured, digitised and simulated data are never mixed. Hashes are computed from the files the server is running on." flush>
      <div tabIndex={0} className="table-wrap"><table className="tbl"><caption className="sr-only">Datasets</caption><thead><tr><th>Dataset</th><th>Kind</th><th>Fluids and surfaces</th><th>Licence</th><th>Used for</th><th>SHA-256</th></tr></thead>
        <tbody>{d.datasets.map(x => <tr key={x.key}><td className="wrap"><strong>{x.ref}</strong><small className="sub-id">{x.path} · {x.files} files</small></td><td><Badge tone={x.kind === 'experimental' ? 'ok' : x.kind === 'digitised' ? 'warn' : 'sim'}>{x.kind}</Badge></td><td className="wrap small muted">{x.fluids}. {x.surfaces}</td>
          <td>{x.licence ?? <span className="faint">not recorded</span>}</td><td className="wrap small muted">{x.used_by.length ? x.used_by.map(sci).join('; ') : 'stored, not used by a model'}</td><td>{hash(x.sha256)}</td></tr>)}</tbody></table></div>
    </Panel>
  );
}

function Experiments({ d }: { d: Programme }) {
  const [q, setQ] = useState(''), [kind, setKind] = useState<'all' | 'model' | 'study'>('all'), [open, setOpen] = useState<string | null>(null);
  const rows = d.experiments.filter(e => (kind === 'all' || (kind === 'model') === !!e.config) && `${e.name} ${e.note ?? ''}`.toLowerCase().includes(q.toLowerCase())), sel = d.experiments.find(e => e.name === open);
  const cols: Col[] = [
    { key: 'name', label: 'Experiment', fmt: v => <button type="button" className="link mono" onClick={() => setOpen(o => o === v ? null : String(v))}>{String(v)}</button> }, { key: 'note', label: 'What it is', wrap: true, fmt: v => sci(String(v ?? 'Research study, see its report')) },
    { key: 'split', label: 'Split', fmt: v => String(v ?? '–') }, { key: 'rmse', label: 'RMSE', num: true, fmt: v => fmt(v as number, 4) },
    { key: 'recomputed', label: 'Status', fmt: v => v === null ? <Badge tone="info">recorded</Badge> : v ? <Badge tone="ok">reproduced from file</Badge> : <Badge tone="bad">mismatch</Badge> }, { key: 'commit', label: 'Commit', fmt: v => <Commit id={v as string | null} /> },
  ];
  return (
    <Panel id="experiments" title="Experiment registry" sub="Every folder in experiments/. Choose a name for its configuration." flush actions={<><input className="input" type="search" placeholder="Filter experiments" aria-label="Filter experiments" value={q} onChange={e => setQ(e.target.value)} /><Segmented label="Kind" value={kind} onChange={setKind} options={[['all', 'All'], ['model', 'Model runs'], ['study', 'Studies']]} /></>}>
      {sel && <div className="panel-b detail tab-body"><div className="row between"><h3>{sel.name}</h3><button type="button" className="btn sm" onClick={() => setOpen(null)}>Close</button></div>
        <KV rows={[['Result file', sel.path], ['Configuration', sel.config ? JSON.stringify(sel.config) : 'in the study script'], ['Seed and split', sel.config ? `fixed folds (${sel.split}), bootstrap seed 23` : 'stated in the report'], ['Code SHA-256', sel.code_sha256?.slice(0, 16) ?? '–'], ['Run time', sel.wall_s ? `${fmt(sel.wall_s, 0)} s` : '–'], ['Report', sel.report ?? '–']]} />
        {sel.config ? <Copy text={`python -m di3.run ${sel.name}`} label="Copy the command" /> : null}</div>}
      <DataTable key={q + kind} rows={rows as unknown as Row[]} cols={cols} pageSize={10} caption="Experiments" />
    </Panel>
  );
}

function Tests({ d }: { d: Programme }) {
  return (
    <Panel id="tests" title="Tests" sub={d.tests ? `Last saved run ${d.tests.date} at ${d.tests.commit}` : undefined}>
      {!d.tests && <p className="muted">No test run has been saved with this build.</p>}
      {d.tests?.suites.map(s => { const n = s.pass + s.fail + s.skip; return <div key={s.name} className="suite"><div className="row between"><strong>{s.name}</strong><span className="mono small">{s.pass} passed, {s.fail} failed, {s.skip} skipped</span></div>
        <div className="meter" aria-hidden="true"><i style={{ width: `${s.pass / n * 100}%` }} /><i className="f" style={{ width: `${s.fail / n * 100}%` }} /></div>
        {s.notable.length > 0 && <details><summary>{s.fail ? 'Failed and skipped' : 'Skipped, with reasons'}</summary><ul className="small">{s.notable.map(c => <li key={c.name}><span className="mono xs">{c.name.split('::').at(-1)}</span>{c.reason && <div className="muted">{c.reason}</div>}</li>)}</ul></details>}</div> })}
    </Panel>
  );
}

function Checks({ d }: { d: Programme }) {
  return (
    <Panel id="reproducibility" title="Reproducibility checklist" sub="Recomputed by the server unless a date is shown">
      <ul className="ticks">{d.checks.map(c => <li key={c.key} className={c.ok ? 'ok' : 'warn'}><Icon name={c.ok ? 'ok' : 'warn'} size={16} title={c.ok ? 'Done' : 'Open'} /><span>{c.label}<small>{c.detail}{c.how !== 'checked now' && `, ${c.how}`}</small></span></li>)}</ul>
    </Panel>
  );
}

const STATE: [NonNullable<Programme['roadmap']>[number]['state'], string][] = [['done', 'Completed'], ['active', 'In progress'], ['blocked', 'Blocked'], ['planned', 'Planned']];
function Roadmap({ d }: { d: Programme }) {
  return (
    <Panel id="roadmap" title="Research roadmap" sub="Negative results are listed as completed work">
      <div className="lanes">{STATE.map(([k, t]) => { const r = d.roadmap?.filter(x => x.state === k) ?? []; return <section key={k} className={`lane ${k}`}><h3>{t}<span className="mono">{r.length}</span></h3><ul>{r.map(x => <li key={x.title}><strong>{x.title}</strong><p>{x.note}</p>{x.ref && <code>{x.ref}</code>}</li>)}</ul></section> })}</div>
    </Panel>
  );
}

function ModelsPanel() {
  const m = useQuery('models', s => api.models({ signal: s })), meta = useQuery('metadata', s => api.metadata({ signal: s }));
  const card = (k: string, v: string, role: ReactNode, rows: [ReactNode, ReactNode][]) => <div key={k} className="mcard"><div className="row between"><h3>{k}</h3><span className="mono small">v{v}</span></div><p className="small muted">{role}</p><KV rows={rows} /></div>;
  return (
    <Panel id="models" title="Model versions" sub="Model cards served by the API">
      {(m.error || meta.error) && <ErrorBox error={m.error ?? meta.error} what="Model cards" />}{(m.loading || meta.loading) && <Loading lines={4} />}
      <div className="grid g2">{meta.data && card('Baseline GP', meta.data.release.version, 'Default model. Frozen release, never refitted.', [['Selected', meta.data.release.selected], ['Data hashes', `${Object.keys((meta.data.release.data_hashes as object) ?? {}).length} files`], ['Trained with Python', String(meta.data.release.python ?? '–')]])}
        {m.data && Object.values(m.data).map(c => card(c.name, c.version, sci(c.role), [['Created', c.created.slice(0, 10)], ['Code', c.code_commit.slice(0, 7)], ['Experiment', c.experiment ?? '–']]))}</div>
      <div style={{ marginTop: 14 }}><Provenance><code>/api/models</code> · <code>/api/metadata</code></Provenance></div>
    </Panel>
  );
}
