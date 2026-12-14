import { Fragment, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../api'

type Run = { id: string; kind: string; status: string; created: number; params: Record<string, unknown>; result: unknown; error: string | null }
const KINDS = ['', 'predict', 'curve', 'wettability', 'compare', 'design', 'recommend', 'sem', 'cfd']

// One line summary of a stored result, so the list is readable without opening every run.
export function summary(r: Run): string {
  const res = r.result as Record<string, unknown> | unknown[] | null
  if (r.error) return r.error
  if (!res) return '–'
  if (Array.isArray(res)) return `${res.length} rows`
  if (typeof res.beta_max === 'number') return `βmax ${res.beta_max.toFixed(3)}`
  if (typeof res.phi === 'number') return `φ ${res.phi.toFixed(3)}`
  return Object.keys(res).slice(0, 4).join(', ')
}

export default function Runs() {
  const [kind, setKind] = useState('')
  const [open, setOpen] = useState<string | null>(null)
  const runs = useQuery({ queryKey: ['runs', kind], queryFn: () => api.get<Run[]>(`/api/runs?limit=100${kind ? `&kind=${kind}` : ''}`) })
  return (
    <div style={{ display: 'grid', gap: 16 }}>
      <div className="card form" style={{ maxWidth: 320 }}>
        <label>Kind<select value={kind} onChange={e => setKind(e.target.value)}>{KINDS.map(k => <option key={k} value={k}>{k || 'All'}</option>)}</select></label>
      </div>
      <div className="card">
        {runs.isError && <p className="error" role="alert">{runs.error.message}</p>}
        <table>
          <thead><tr><th>Time</th><th>Kind</th><th>Status</th><th>Result</th><th>Id</th></tr></thead>
          <tbody>
            {(runs.data ?? []).map(r => <Fragment key={r.id}>
              <tr onClick={() => setOpen(open === r.id ? null : r.id)} style={{ cursor: 'pointer' }} aria-expanded={open === r.id}>
                <td>{new Date(r.created * 1000).toLocaleString()}</td><td>{r.kind}</td>
                <td className={r.status === 'failed' ? 'bad' : r.status === 'done' ? 'ok' : ''}>{r.status}</td>
                <td>{summary(r)}</td><td><code>{r.id}</code></td>
              </tr>
              {open === r.id && <tr><td colSpan={5}>
                <pre style={{ fontSize: 12, maxHeight: 320, overflow: 'auto', margin: 0 }}>{JSON.stringify({ params: r.params, result: r.result }, null, 2)}</pre>
              </td></tr>}
            </Fragment>)}
            {runs.data?.length === 0 && <tr><td colSpan={5} className="muted">No stored runs.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  )
}
