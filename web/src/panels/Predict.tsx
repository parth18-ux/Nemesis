import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { api, type Prediction } from '../api'
import { DEFAULT_FLUID, FluidForm, fluidOf } from '../FluidForm'
import Plot from '../Plot'

type Pt = { V: number; beta_max: number; lower: number; upper: number; within: boolean }

export default function Predict() {
  const [fl, setFl] = useState(DEFAULT_FLUID)
  const [surface, setSurface] = useState('D200')
  const [custom, setCustom] = useState({ phi: 0.3, depth_um: 25 })
  const surfaces = useQuery({ queryKey: ['surfaces'], queryFn: api.surfaces })
  const body = () => ({ ...fluidOf(fl), surface, ...(surface === 'custom' ? custom : {}) })
  const run = useMutation({
    mutationFn: async () => {
      const [p, curve] = await Promise.all([api.predict(body()), api.post<Pt[]>('/api/predict/curve', { ...body(), n: 40 })])
      return { p, curve }
    },
  })
  return (
    <div className="grid">
      <form className="card form" onSubmit={e => { e.preventDefault(); run.mutate() }}>
        <FluidForm value={fl} onChange={setFl} />
        <label>Surface
          <select value={surface} onChange={e => setSurface(e.target.value)}>
            {Object.keys(surfaces.data ?? {}).map(s => <option key={s}>{s}</option>)}
            <option value="custom">Custom (enter φ and depth)</option>
          </select>
        </label>
        {surface === 'custom' && <>
          <label>Plateau fraction φ<input type="number" step="0.01" min="0" max="1" value={custom.phi} onChange={e => setCustom({ ...custom, phi: e.target.valueAsNumber })} /></label>
          <label>Channel depth (µm)<input type="number" step="1" value={custom.depth_um} onChange={e => setCustom({ ...custom, depth_um: e.target.valueAsNumber })} /></label>
        </>}
        <button className="btn" disabled={run.isPending}>{run.isPending ? 'Predicting…' : 'Predict βmax'}</button>
        {run.isError && <p className="error" role="alert">{run.error.message}</p>}
      </form>
      <div style={{ display: 'grid', gap: 16 }}>
        {run.data ? <Result p={run.data.p} curve={run.data.curve} V={fl.V} />
          : <div className="card muted">Choose a fluid, impact and surface, then predict. The result shows the calibrated 90% interval and whether the input lies inside the validated domain.</div>}
      </div>
    </div>
  )
}

function Result({ p, curve, V }: { p: Prediction; curve: Pt[]; V: number }) {
  const ok = p.reliability.status === 'within_validated_domain'
  const f = (x: number, d = 3) => x.toFixed(d)
  return <>
    <div className="card">
      <div className="muted">Predicted maximum spreading ratio βmax</div>
      <div className="hero">{f(p.beta_max)}</div>
      <div>90% interval {f(p.interval90.lower)} to {f(p.interval90.upper)} <span className="muted">({p.interval90.method})</span></div>
      <p className={ok ? 'ok' : 'warn'} role="status">{ok ? '✓ Within the validated domain' : '⚠ Outside the validated domain'}</p>
      {p.reliability.reasons.length > 0 && <ul>{p.reliability.reasons.map(r => <li key={r}>{r}</li>)}</ul>}
      <table><tbody>
        {Object.entries(p.physics).map(([k, v]) => <tr key={k}><th>{k}</th><td>{v < 0.01 ? v.toExponential(2) : v.toFixed(3)}</td></tr>)}
        <tr><th>φ / depth</th><td>{p.descriptors.phi?.toFixed(3)} / {p.descriptors.depth_um} µm <span className="muted">({p.descriptors.source})</span></td></tr>
        <tr><th>Model</th><td>{p.model.name} {p.model.version}</td></tr>
      </tbody></table>
    </div>
    <div className="card">
      <div className="muted">βmax against impact speed (other inputs fixed); band = calibrated 90% interval</div>
      <Plot label="Predicted beta max against impact speed with 90 percent interval band" data={[
        { x: curve.map(c => c.V), y: curve.map(c => c.upper), mode: 'lines', line: { width: 0 }, hoverinfo: 'skip', showlegend: false },
        { x: curve.map(c => c.V), y: curve.map(c => c.lower), mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(37,125,224,0.18)', name: '90% interval', hovertemplate: '%{y:.3f}' },
        { x: curve.map(c => c.V), y: curve.map(c => c.beta_max), mode: 'lines', line: { width: 2, color: '#257de0' }, name: 'Prediction', hovertemplate: '%{y:.3f}' },
        { x: [V], y: [p.beta_max], mode: 'markers', marker: { size: 10, color: '#257de0', line: { width: 2, color: '#fff' } }, name: 'This impact', hovertemplate: '%{y:.3f}' },
      ]} layout={{ xaxis: { title: { text: 'Impact speed V (m/s)' } }, yaxis: { title: { text: 'βmax' } } }} />
    </div>
  </>
}
