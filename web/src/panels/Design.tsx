import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { api, FLUIDS, type Interval } from '../api'
import { DEFAULT_FLUID, FluidForm, fluidOf } from '../FluidForm'
import Plot from '../Plot'

type Objective = 'max' | 'min' | 'target'
type CompareRow = { surface: string; beta_max: number; interval90: Interval; reliability: string }
type DesignRow = {
  depth_family: string; depth_um: number; spacing_um: number; phi_interpolated: number; beta_per_fluid: number[]
  mean_interval_width: number; score: number; outside_validated_domain: boolean; note: string
}
type RecRow = { design: string; phi_interpolated: number; variance_reduction_pct: number; per_cost: number }

const TABS = ['Compare surfaces', 'Design a texture', 'Next experiment'] as const
const OBJ: Record<Objective, string> = { max: 'Largest spreading', min: 'Smallest spreading', target: 'Closest to a target βmax' }
const FAMILY_COLOR: Record<string, string> = { D: '#257de0', S: '#c4532b' }

function ObjectiveFields({ o, t, set }: { o: Objective; t: number; set: (o: Objective, t: number) => void }) {
  return <>
    <label>Goal
      <select value={o} onChange={e => set(e.target.value as Objective, t)}>
        {(Object.keys(OBJ) as Objective[]).map(k => <option key={k} value={k}>{OBJ[k]}</option>)}
      </select>
    </label>
    {o === 'target' && <label>Target βmax<input type="number" step="0.05" min="0" value={t} onChange={e => set(o, e.target.valueAsNumber)} /></label>}
  </>
}

const Err = ({ e }: { e: Error | null }) => e && <p className="error" role="alert">{e.message}</p>
const Flag = ({ out }: { out: boolean }) => out ? <span className="warn" title="Outside the validated domain">⚠ outside</span> : <span className="ok">within</span>

function Compare() {
  const [fl, setFl] = useState(DEFAULT_FLUID)
  const [obj, setObj] = useState<{ o: Objective; t: number }>({ o: 'max', t: 2 })
  const run = useMutation({ mutationFn: () => api.post<CompareRow[]>('/api/compare', { ...fluidOf(fl), objective: obj.o, target: obj.t }) })
  return (
    <div className="grid">
      <form className="card form" onSubmit={e => { e.preventDefault(); run.mutate() }}>
        <FluidForm value={fl} onChange={setFl} />
        <ObjectiveFields o={obj.o} t={obj.t} set={(o, t) => setObj({ o, t })} />
        <button className="btn" disabled={run.isPending}>Rank surfaces</button>
        <Err e={run.error} />
      </form>
      <div className="card">
        {!run.data ? <p className="muted">Ranks every known surface for one fluid and impact. Intervals are calibrated 90% intervals.</p> :
          <table>
            <thead><tr><th>Rank</th><th>Surface</th><th>βmax</th><th>90% interval</th><th>Domain</th></tr></thead>
            <tbody>{run.data.map((r, i) => <tr key={r.surface}>
              <td>{i + 1}</td><td>{r.surface}</td><td>{r.beta_max.toFixed(3)}</td>
              <td>{r.interval90.lower.toFixed(3)} to {r.interval90.upper.toFixed(3)}</td>
              <td><Flag out={r.reliability !== 'within_validated_domain'} /></td>
            </tr>)}</tbody>
          </table>}
      </div>
    </div>
  )
}

function Design() {
  const [names, setNames] = useState<string[]>(['Water', '60 wt% glycerol'])
  const [imp, setImp] = useState({ D_mm: 2.4, V: 1.2 })
  const [obj, setObj] = useState<{ o: Objective; t: number }>({ o: 'min', t: 2 })
  const [robust, setRobust] = useState(true)
  const run = useMutation({
    mutationFn: () => api.post<DesignRow[]>('/api/design', {
      fluids: names.map(n => FLUIDS[n]), ...imp, objective: obj.o, target: obj.t, robust,
    }),
  })
  const toggle = (n: string) => setNames(names.includes(n) ? names.filter(x => x !== n) : [...names, n])
  const series = run.data ? Object.keys(FAMILY_COLOR).map(f => {
    const r = run.data.filter(x => x.depth_family === f).sort((a, b) => a.spacing_um - b.spacing_um)
    return { x: r.map(x => x.spacing_um), y: r.map(x => x.score), name: `${f} family (${r[0]?.depth_um} µm deep)`, mode: 'lines+markers',
      line: { color: FAMILY_COLOR[f], width: 2 }, marker: { size: 8, color: FAMILY_COLOR[f], line: { color: '#fff', width: 2 } } }
  }) : []
  return (
    <div className="grid">
      <form className="card form" onSubmit={e => { e.preventDefault(); run.mutate() }}>
        <fieldset style={{ border: 0, padding: 0, margin: 0, display: 'grid', gap: 4 }}>
          <legend className="muted" style={{ fontSize: 13 }}>Fluids the texture must work for</legend>
          {Object.keys(FLUIDS).map(n => <label key={n} style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
            <input type="checkbox" checked={names.includes(n)} onChange={() => toggle(n)} />{n}</label>)}
        </fieldset>
        <label>Drop diameter D0 (mm)<input type="number" step="0.01" value={imp.D_mm} onChange={e => setImp({ ...imp, D_mm: e.target.valueAsNumber })} /></label>
        <label>Impact speed V (m/s)<input type="number" step="0.01" value={imp.V} onChange={e => setImp({ ...imp, V: e.target.valueAsNumber })} /></label>
        <ObjectiveFields o={obj.o} t={obj.t} set={(o, t) => setObj({ o, t })} />
        <label style={{ display: 'flex', gap: 6, alignItems: 'center' }}><input type="checkbox" checked={robust} onChange={e => setRobust(e.target.checked)} />Score by the worst fluid (robust)</label>
        <button className="btn" disabled={run.isPending || names.length === 0}>Search designs</button>
        <Err e={run.error} />
      </form>
      <div style={{ display: 'grid', gap: 16 }}>
        {!run.data ? <div className="card muted">Searches channel spacings 50 to 800 µm in both depth families. φ for unmade spacings is interpolated between SEM measured surfaces, so those rows are estimates, not measurements.</div> : <>
          <div className="card">
            <Plot label="Design score against channel spacing for each depth family; lower is better" data={series}
              layout={{ xaxis: { title: { text: 'channel spacing (µm)' }, type: 'log', tickvals: [50, 100, 200, 400, 600, 800] }, yaxis: { title: { text: 'score (lower is better)' } } }} />
          </div>
          <div className="card">
            <table>
              <thead><tr><th>Rank</th><th>Family</th><th>Spacing (µm)</th><th>φ</th><th>βmax per fluid</th><th>Mean interval width</th><th>Domain</th><th>Source of φ</th></tr></thead>
              <tbody>{run.data.slice(0, 8).map((r, i) => <tr key={r.depth_family + r.spacing_um}>
                <td>{i + 1}</td><td>{r.depth_family}</td><td>{r.spacing_um.toFixed(0)}</td><td>{r.phi_interpolated.toFixed(3)}</td>
                <td>{r.beta_per_fluid.map(b => b.toFixed(2)).join(', ')}</td><td>{r.mean_interval_width.toFixed(3)}</td>
                <td><Flag out={r.outside_validated_domain} /></td><td className="muted">{r.note}</td>
              </tr>)}</tbody>
            </table>
          </div>
        </>}
      </div>
    </div>
  )
}

function Recommend() {
  const [n, setN] = useState(5)
  const [cost, setCost] = useState({ D: 1, S: 1 })
  const run = useMutation({ mutationFn: () => api.post<RecRow[]>('/api/recommend', { n, cost }) })
  return (
    <div className="grid">
      <form className="card form" onSubmit={e => { e.preventDefault(); run.mutate() }}>
        <label>Number of suggestions<input type="number" min="1" max="10" value={n} onChange={e => setN(e.target.valueAsNumber)} /></label>
        <label>Relative cost, D family<input type="number" step="0.1" min="0.1" value={cost.D} onChange={e => setCost({ ...cost, D: e.target.valueAsNumber })} /></label>
        <label>Relative cost, S family<input type="number" step="0.1" min="0.1" value={cost.S} onChange={e => setCost({ ...cost, S: e.target.valueAsNumber })} /></label>
        <button className="btn" disabled={run.isPending}>{run.isPending ? 'Computing…' : 'Suggest next surface'}</button>
        <Err e={run.error} />
      </form>
      <div className="card">
        {!run.data ? <p className="muted">Ranks candidate surfaces by how much a standard 25 impact test on them would reduce the model's uncertainty over all candidates (integrated variance reduction), per unit cost.</p> :
          <table>
            <thead><tr><th>Rank</th><th>Candidate</th><th>φ (interpolated)</th><th>Variance reduction</th><th>Per unit cost</th></tr></thead>
            <tbody>{run.data.map((r, i) => <tr key={r.design}>
              <td>{i + 1}</td><td>{r.design}</td><td>{r.phi_interpolated.toFixed(3)}</td>
              <td>{r.variance_reduction_pct.toFixed(1)}%</td><td>{r.per_cost.toFixed(1)}</td>
            </tr>)}</tbody>
          </table>}
      </div>
    </div>
  )
}

export default function DesignPanel() {
  const [tab, setTab] = useState<(typeof TABS)[number]>(TABS[0])
  return <>
    <div role="tablist" style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
      {TABS.map(t => <button key={t} role="tab" aria-selected={t === tab} className={t === tab ? 'btn' : 'btn ghost'} onClick={() => setTab(t)}>{t}</button>)}
    </div>
    {tab === TABS[0] ? <Compare /> : tab === TABS[1] ? <Design /> : <Recommend />}
  </>
}
