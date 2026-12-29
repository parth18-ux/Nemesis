import { useEffect, useMemo, useState } from 'react';
import { api, type ApiError } from '../api/client';
import type { CFDIn, CFDResult, DI3Prediction, FluidIn, Row, Run } from '../api/types';
import { Legend, XYChart } from '../charts/charts';
import { Alert, Badge, Empty, ErrorBox, KV, Loading, NumberField, PageHead, Panel, Provenance, SelectField, Tabs } from '../components/ui';
import { toSI } from '../features/fluids';
import { FluidFields, impactErrors, useImpact, useReference, type ImpactState } from '../features/impact';
import { useAction, useQuery } from '../hooks/useApi';
import { fmt, sig, when } from '../utils/format';

const TONE = { queued: 'muted', running: 'info', done: 'sim', failed: 'bad' } as const;
export const JobBadge = ({ status }: { status: Run['status'] }) => <Badge tone={TONE[status]}>{status === 'done' ? 'simulated' : status}</Badge>;

interface Extra { theta: number; theta_rec: number; ln_ratio: number; level: number; t_end: number }

function cfdErrors(s: ImpactState, x: Extra) {
  const e = impactErrors({ ...s, surface: 'D200' }, 'baseline');
  if (!(x.theta > 30 && x.theta <= 180)) e.push('contact angle must be above 30 and at most 180°');
  if (Number.isFinite(x.theta_rec) && !(x.theta_rec > 0 && x.theta_rec <= x.theta)) e.push('receding angle must be above 0 and not exceed the contact angle');
  if (Number.isFinite(x.ln_ratio) && !(x.ln_ratio >= 0 && x.ln_ratio <= 20)) e.push('Cox-Voinov ln(L/l) must be between 0 and 20');
  if (!(x.t_end > 0 && x.t_end <= 10)) e.push('end time must be above 0 and at most 10 D₀/V');
  return e;
}

export default function Cfd() {
  const { fluids, release } = useReference();
  const health = useQuery('health', s => api.health({ signal: s }));
  const [s, set] = useImpact();
  const [x, setX] = useState<Extra>({ theta: 160, theta_rec: NaN, ln_ratio: NaN, level: 8, t_end: 4 });
  const [tab, setTab] = useState<'saved' | 'jobs'>('saved');
  const [open, setOpen] = useState<string | null>(null);
  const [nonce, setNonce] = useState(0);
  const cfd = health.data?.services?.cfd;
  const sub = useAction((signal, b: CFDIn) => api.cfdSubmit(b, { signal }));
  const errors = cfdErrors(s, x);
  const noSolver = cfd?.available === false || sub.error?.status === 503;
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); if (errors.length || sub.busy || noSolver) return;
    const b: CFDIn = { D_mm: s.D_mm, V: s.V, ...toSI(s), theta: x.theta, level: x.level, t_end: x.t_end };
    if (Number.isFinite(x.ln_ratio)) b.ln_ratio = x.ln_ratio;
    if (Number.isFinite(x.theta_rec)) b.theta_rec = x.theta_rec;
    const r = await sub.run(b); if (r) { setOpen(r.data.id); setTab('jobs'); setNonce(n => n + 1) }
  };
  return (
    <>
      <PageHead eyebrow="Simulation and records" title="CFD simulation workspace">
        An axisymmetric Basilisk volume of fluid simulation of a drop hitting a smooth wall, with a static or Cox-Voinov dynamic contact angle.
        Below 130° the angle follows the moving contact line by default. The spread is that of the main body of liquid, without droplets thrown off the rim.
        Everything on this page is simulated. It is never mixed with measurements.
      </PageHead>
      {noSolver && <div style={{ marginBottom: 16 }}><Alert tone="warn" title="Live simulation is not available on this server">
        <p>{sub.error?.status === 503 ? sub.error.message : cfd?.reason}. You can browse the saved sweep below. To run your own case, install the project locally and build the solver as described in the README.</p></Alert></div>}
      <div className="split">
        <form className="panel" onSubmit={submit} aria-label="Simulation inputs"><div className="panel-b stack">
          <FluidFields s={s} set={set} fluids={fluids} />
          <div className="fields two"><NumberField label="V" unit="m/s" value={s.V} onChange={V => set({ V })} /><NumberField label="D₀" unit="mm" value={s.D_mm} onChange={D_mm => set({ D_mm })} /></div>
          <fieldset className="fields two"><legend>Wall</legend>
            <NumberField label="Contact angle" unit="°" value={x.theta} onChange={theta => setX({ ...x, theta })} />
            <NumberField label="Receding angle" unit="°" value={x.theta_rec} onChange={theta_rec => setX({ ...x, theta_rec })} optional hint="blank = same" />
            <NumberField label="Cox-Voinov ln(L/l)" unit="0 to 20" value={x.ln_ratio} onChange={ln_ratio => setX({ ...x, ln_ratio })} optional hint="blank = automatic, 0 = static" />
          </fieldset>
          <fieldset className="fields two"><legend>Numerics</legend>
            <SelectField label="Grid level" value={String(x.level)} onChange={v => setX({ ...x, level: +v })}>{[7, 8, 9].map(l => <option key={l}>{l}</option>)}</SelectField>
            <NumberField label="End time" unit="D₀/V" value={x.t_end} onChange={t_end => setX({ ...x, t_end })} />
          </fieldset>
          {errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
          {sub.error && sub.error.status !== 503 && <ErrorBox error={sub.error} what="Job submission" />}
          <button className="btn primary block" disabled={!!errors.length || sub.busy || noSolver || health.loading}>{sub.busy ? <><span className="spinner" />Submitting</> : noSolver ? 'Solver not installed here' : 'Submit simulation'}</button>
        </div></form>
        <div>
          <Tabs label="Simulations" value={tab} onChange={setTab} options={[['saved', 'Saved sweep'], ['jobs', 'Live jobs']]} />
          {tab === 'saved' ? <Saved s={s} theta={x.theta} fluids={release?.fluids} /> : <Jobs open={open} setOpen={setOpen} nonce={nonce} />}
        </div>
      </div>
    </>
  );
}

const nearest = (xs: number[], v: number, d: (a: number, b: number) => number) => xs.reduce((a, b) => d(b, v) < d(a, v) ? b : a);

/** The saved sweep run closest to the inputs, on the grid it was run on. Never interpolated. */
export function nearestRun(rows: Row[], gly: number, We: number, theta: number) {
  const mine = rows.filter(r => r.gly === gly); if (!mine.length) return undefined;
  const w = nearest([...new Set(mine.map(r => r.We as number))], We, (a, b) => Math.abs(Math.log(a / b)));
  const t = nearest([...new Set(mine.map(r => r.theta as number))], theta, (a, b) => Math.abs(a - b));
  return mine.find(r => r.We === w && r.theta === t);
}

function Saved({ s, theta, fluids }: { s: ImpactState; theta: number; fluids?: Record<string, { rho: number; mu: number; sigma: number }> }) {
  const d = useQuery('dataset:cfd', sg => api.dataset('cfd', {}, { signal: sg }));
  const f = toSI(s), We = f.rho * s.V ** 2 * s.D_mm / 1000 / f.sigma, Re = f.rho * s.V * s.D_mm / 1000 / f.mu;
  const all = useMemo(() => d.data?.rows ?? [], [d.data]);
  // a custom fluid is matched to the sweep fluid with the closest viscosity, and the page says so
  const gly = s.fluid !== 'custom' ? +s.fluid : fluids ? +Object.entries(fluids).reduce((a, b) => Math.abs(Math.log(b[1].mu / f.mu)) < Math.abs(Math.log(a[1].mu / f.mu)) ? b : a)[0] : 0;
  const auto = useMemo(() => We > 0 && theta > 0 ? nearestRun(all, gly, We, theta) : undefined, [all, gly, We, theta]);
  const [picked, setPicked] = useState<Row | null>(null);
  useEffect(() => setPicked(null), [gly, We, theta]);
  const cur = picked ?? auto;
  const mine = all.filter(r => r.gly === gly);
  const Ws = [...new Set(mine.map(r => r.We as number))].sort((a, b) => a - b), Ts = [...new Set(mine.map(r => r.theta as number))].sort((a, b) => a - b);
  const far = !!cur && (Math.abs(Math.log((cur.We as number) / We)) > Math.log(1.5) || Math.abs((cur.theta as number) - theta) > 15);
  if (d.error) return <ErrorBox error={d.error} what="Saved simulations" onRetry={d.reload} />;
  if (!d.data) return <Loading label="Loading saved simulations" lines={5} />;
  const st = d.data.settings ?? {};
  return (
    <div className="stack">
      {cur && <Panel title={picked ? 'Selected saved run' : 'Saved run nearest your inputs'} actions={<Badge tone="sim">Precomputed simulation</Badge>}>
        <div className="stack">
          <div className="stat"><div className="k">Simulated β<sub>max</sub></div><div className="hero-number sim" data-testid="cfd-beta">{fmt(cur.beta_cfd as number, 3)}</div></div>
          {far && <Alert tone="warn">This run is far from your inputs. It is shown as it was computed, not interpolated.</Alert>}
          {s.fluid === 'custom' && <Alert tone="info">Your fluid is custom. The sweep fluid with the closest viscosity is shown{gly ? ` (${gly} wt% glycerol)` : ' (water)'}.</Alert>}
          <div tabIndex={0} className="table-wrap"><table className="tbl"><thead><tr><th /><th className="num">We</th><th className="num">Re</th><th className="num">θ °</th><th className="num">V m/s</th><th className="num">D₀ mm</th></tr></thead><tbody>
            <tr><td>Saved run</td><td className="num">{sig(cur.We as number)}</td><td className="num">{sig(cur.Re as number)}</td><td className="num">{sig(cur.theta as number)}</td><td className="num">{fmt(cur.V as number, 2)}</td><td className="num">{String(st.D_mm)}</td></tr>
            <tr><td>Your inputs</td><td className="num">{sig(We)}</td><td className="num">{sig(Re)}</td><td className="num">{sig(theta)}</td><td className="num">{fmt(s.V, 2)}</td><td className="num">{fmt(s.D_mm, 2)}</td></tr></tbody></table></div>
          <p className="xs faint" style={{ margin: 0 }}>Peak at t = {fmt(cur.t_max as number, 2)} D₀/V. The sweep stored β<sub>max</sub> and its time only, so there is no spreading curve; live jobs return the full curve.</p>
        </div>
      </Panel>}
      <Panel title={`All saved runs for ${gly ? `${gly} wt% glycerol` : 'water'}`} sub="βmax by We and contact angle · choose a cell" flush>
        <div tabIndex={0} className="table-wrap"><table className="tbl"><thead><tr><th className="num">We</th>{Ts.map(t => <th key={t} className="num">θ {fmt(t, 1)}°</th>)}</tr></thead>
          <tbody>{Ws.map(w => <tr key={w}><td className="num">{fmt(w, 0)}</td>{Ts.map(t => { const r = mine.find(q => q.We === w && q.theta === t);
            return <td key={t} className="num">{r ? <button className="btn ghost sm" aria-pressed={r === cur} style={r === cur ? { background: 'var(--sim-soft)', color: 'var(--sim)' } : undefined} onClick={() => setPicked(r)}>{r.beta_cfd == null ? 'failed' : fmt(r.beta_cfd as number, 3)}</button> : '–'}</td> })}</tr>)}</tbody></table></div>
        <div className="panel-b stack" style={{ gap: 8 }}>
          <Provenance>{d.data.source} · {d.data.note} · {all.length} runs · end time {String(st.t_end)} D₀/V, smooth wall</Provenance>
          <p className="xs faint" style={{ margin: 0 }}>Level {String(st.level)} is not mesh converged at high We, so values that break the trend should be read with care.</p>
        </div>
      </Panel>
    </div>
  );
}

function Jobs({ open, setOpen, nonce }: { open: string | null; setOpen: (id: string) => void; nonce: number }) {
  const [jobs, setJobs] = useState<Run[] | null>(null); const [err, setErr] = useState<ApiError>();
  // polls only while something is queued or running
  useEffect(() => {
    let live = true, t: ReturnType<typeof setTimeout>; const c = new AbortController();
    const go = () => api.cfdJobs({ signal: c.signal }).then(r => { if (!live) return; setJobs(r.data); setErr(undefined); if (r.data.some(j => j.status === 'queued' || j.status === 'running')) t = setTimeout(go, 3000) }, e => live && setErr(e));
    go(); return () => { live = false; clearTimeout(t); c.abort() };
  }, [nonce]);
  const cur = jobs?.find(j => j.id === open) ?? jobs?.[0];
  if (err) return <ErrorBox error={err} what="Job list" />;
  if (!jobs) return <Loading label="Loading jobs" lines={3} />;
  if (!jobs.length) return <Panel><Empty>No live jobs on this server yet.</Empty></Panel>;
  return (
    <div className="stack">
      {cur && <JobView job={cur} />}
      <Panel title="Jobs" flush><div tabIndex={0} className="table-wrap"><table className="tbl"><thead><tr><th>Job</th><th>State</th><th className="num">V m/s</th><th className="num">θ °</th><th className="num">β simulated</th><th>Submitted</th></tr></thead>
        <tbody>{jobs.map(j => <tr key={j.id} className={j.id === cur?.id ? 'sel' : undefined}><td><button className="btn ghost sm mono" onClick={() => setOpen(j.id)}>{j.id}</button></td><td><JobBadge status={j.status} /></td>
          <td className="num">{fmt(j.params.V as number, 2)}</td><td className="num">{fmt(j.params.theta as number, 0)}</td><td className="num">{fmt((j.result as CFDResult | null)?.beta_max, 3)}</td><td>{when(j.created)}</td></tr>)}</tbody></table></div></Panel>
    </div>
  );
}

export function JobView({ job }: { job: Run }) {
  const r = job.result as CFDResult | null, p = job.params as unknown as CFDIn;
  const gp = useAction((signal, b: FluidIn & { theta_adv: number }) => api.wettability(b, { signal }));
  const g: DI3Prediction | undefined = gp.data;
  const waiting = job.status === 'queued' && Date.now() / 1000 - job.created > 60;
  return (
    <Panel title={`Job ${job.id}`} actions={<JobBadge status={job.status} />}>
      <div className="stack">
        {waiting && <Alert tone="warn" title="Still queued after a minute">No worker seems to be running. Start one with <code>python -m di3.cli worker</code>.</Alert>}
        {job.status === 'failed' && <Alert tone="bad" title="The solver failed"><pre className="code">{job.error}</pre></Alert>}
        {(job.status === 'queued' || job.status === 'running') && <Loading label={job.status === 'queued' ? 'Waiting for the worker' : 'Solver running'} />}
        {r && <>
          <div className="stat"><div className="k">Simulated β<sub>max</sub></div><div className="hero-number sim">{fmt(r.beta_max, 3)}</div></div>
          {r.series?.t.length > 0 && <><XYChart ariaLabel="Simulated spreading diameter over time" xLabel="Time (D₀/V)" yLabel="D/D₀"
            bands={g ? [{ id: 'g', points: [[0, g.interval90.lower, g.interval90.upper], [Math.max(...r.series.t), g.interval90.lower, g.interval90.upper]] }] : []}
            lines={[{ id: 's', color: 'var(--sim)', points: r.series.t.map((t, i) => [t, r.series.D_D0[i]]) }]} hline={g ? { y: g.beta_max, label: 'wettability model βmax' } : undefined} />
            <Legend items={[{ label: 'Simulated D/D₀', color: 'var(--sim)' }, ...(g ? [{ label: 'Wettability model 90% interval', color: 'var(--band)' }] : [])]} /></>}
          {!g && <div><button className="btn sm" disabled={gp.busy} onClick={() => gp.run({ D_mm: p.D_mm, V: p.V, rho: p.rho, mu: p.mu, sigma: p.sigma, theta_adv: p.theta })}>Compare with the wettability model</button></div>}
          {gp.error && <ErrorBox error={gp.error} what="Model comparison" />}
        </>}
        <KV rows={[...(r ? [['Solver', r.solver], ['Re', sig(r.Re)], ['We', sig(r.We)], ['Time of βmax', `${fmt(r.t_max, 2)} D₀/V`]] as [string, string][] : []),
          ['Contact angle', `${p.theta}°`], ['Receding angle', p.theta_rec ? `${p.theta_rec}°` : 'same'], ['Cox-Voinov ln(L/l)', r?.ln_ratio != null ? (r.ln_ratio ? fmt(r.ln_ratio, 2) : '0, static angle') : p.ln_ratio == null ? 'automatic' : String(p.ln_ratio)], ['Grid level', String(p.level)], ['End time', `${p.t_end} D₀/V`]]} />
      </div>
    </Panel>
  );
}
