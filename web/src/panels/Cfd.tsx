import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api'
import { DEFAULT_FLUID, FluidForm, fluidOf } from '../FluidForm'

type Job = {
  id: string; status: 'queued' | 'running' | 'done' | 'failed'; created: number; updated: number; error: string | null
  params: { theta: number; theta_rec: number | null; ln_ratio: number; level: number; V: number; D_mm: number }
  result: { beta_max: number; t_max: number; Re: number; We: number; solver: string } | null
}

export default function Cfd() {
  const qc = useQueryClient()
  const [fl, setFl] = useState(DEFAULT_FLUID)
  const [o, setO] = useState({ theta: 160, theta_rec: 160, ln_ratio: 0, level: 8 })
  const jobs = useQuery({
    queryKey: ['cfd'], queryFn: () => api.get<Job[]>('/api/cfd/jobs'),
    refetchInterval: q => (q.state.data ?? []).some(j => j.status === 'queued' || j.status === 'running') ? 3000 : false,
  })
  const submit = useMutation({
    mutationFn: () => api.post<{ id: string }>('/api/cfd/jobs', { ...fluidOf(fl), ...o }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['cfd'] }),
  })
  const set = (k: keyof typeof o) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setO({ ...o, [k]: Number(e.target.value) })
  const stale = (jobs.data ?? []).some(j => j.status === 'queued' && Date.now() / 1000 - j.created > 30)
  return (
    <div className="grid">
      <form className="card form" onSubmit={e => { e.preventDefault(); submit.mutate() }}>
        <FluidForm value={fl} onChange={setFl} />
        <label>Advancing contact angle (°)<input type="number" step="0.1" value={o.theta} onChange={set('theta')} /></label>
        <label>Receding contact angle (°)<input type="number" step="0.1" value={o.theta_rec} onChange={set('theta_rec')} /></label>
        <label>Cox–Voinov ln(L/ℓ) (0 = static angle)<input type="number" step="0.5" min="0" value={o.ln_ratio} onChange={set('ln_ratio')} /></label>
        <label>Grid level
          <select value={o.level} onChange={set('level')}>
            <option value={7}>7 (fast, coarse)</option><option value={8}>8 (used in the paper)</option><option value={9}>9 (slow)</option>
          </select>
        </label>
        <button className="btn" disabled={submit.isPending}>Run simulation</button>
        {submit.isError && <p className="error" role="alert">{submit.error.message}</p>}
        <p className="muted" style={{ fontSize: 12, margin: 0 }}>Axisymmetric Basilisk VOF. Results are simulated, not measured. A level 8 run takes about 20 to 60 s.</p>
      </form>
      <div className="card">
        {stale && <p className="warn" role="alert">⚠ Jobs have been queued for over 30 s. Is the worker running? Start it with <code>di3 worker</code>.</p>}
        <table>
          <thead><tr><th>Submitted</th><th>V (m/s)</th><th>θ adv / rec</th><th>ln(L/ℓ)</th><th>Level</th><th>Status</th><th>βmax (simulated)</th><th>Re / We</th></tr></thead>
          <tbody>
            {(jobs.data ?? []).map(j => <tr key={j.id}>
              <td>{new Date(j.created * 1000).toLocaleTimeString()}</td><td>{j.params.V}</td>
              <td>{j.params.theta} / {j.params.theta_rec ?? j.params.theta}</td><td>{j.params.ln_ratio}</td><td>{j.params.level}</td>
              <td className={j.status === 'failed' ? 'bad' : j.status === 'done' ? 'ok' : ''} title={j.error ?? ''}>{j.status}</td>
              <td>{j.result ? j.result.beta_max.toFixed(3) : '–'}</td>
              <td>{j.result ? `${j.result.Re.toFixed(0)} / ${j.result.We.toFixed(1)}` : '–'}</td>
            </tr>)}
            {jobs.data?.length === 0 && <tr><td colSpan={8} className="muted">No simulations yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
