import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../api'
import Plot from '../Plot'

type Row = Record<string, number | string | null>
type Info = { kind: string; source: string; note: string; n_rows: number }
type Dataset = Info & { dataset: string; rows: Row[] }

// Default axes per dataset; the loso view is a parity plot. Measured, predicted and simulated data are never overlaid.
const AXES: Record<string, [string, string]> = { moze: ['We', 'beta'], panjan: ['We', 'beta'], loso: ['beta', 'beta_pred'], cfd: ['We', 'beta_cfd'] }
const LOG = new Set(['We', 'Re'])
// Glycerol fraction is ordered, so one hue light to dark.
const GLY_SHADES = ['#8bb8ee', '#5a9be6', '#257de0', '#1b5fae', '#123f75']

export default function Data() {
  const list = useQuery({ queryKey: ['data'], queryFn: () => api.get<Record<string, Info>>('/api/data') })
  const [name, setName] = useState('moze')
  const [surface, setSurface] = useState('')
  const [axes, setAxes] = useState<Record<string, [string, string]>>(AXES)
  const ds = useQuery({ queryKey: ['data', name], queryFn: () => api.get<Dataset>(`/api/data/${name}`) })
  const rows = (ds.data?.rows ?? []).filter(r => !surface || r.surface === surface)
  const cols = ds.data?.rows[0] ? Object.keys(ds.data.rows[0]).filter(c => typeof ds.data!.rows[0][c] === 'number') : []
  const surfaces = [...new Set((ds.data?.rows ?? []).map(r => r.surface).filter(Boolean))] as string[]
  const [x, y] = axes[name]
  const glys = [...new Set(rows.map(r => r.gly as number))].sort((a, b) => a - b)
  const traces = glys.map((g, i) => {
    const r = rows.filter(v => v.gly === g)
    return { x: r.map(v => v[x]), y: r.map(v => v[y]), name: `${g} wt% glycerol`, mode: 'markers', type: 'scattergl',
      marker: { size: 6, color: GLY_SHADES[Math.round(i * (GLY_SHADES.length - 1) / Math.max(glys.length - 1, 1))], opacity: 0.8 } }
  })
  if (name === 'loso' && rows.length) {  // identity line for the parity view
    const v = rows.flatMap(r => [r.beta as number, r.beta_pred as number]); const lo = Math.min(...v), hi = Math.max(...v)
    traces.push({ x: [lo, hi], y: [lo, hi], name: 'perfect prediction', mode: 'lines', type: 'scatter', marker: { size: 0, color: '#5b6676', opacity: 1 } } as never)
  }
  const pick = (i: 0 | 1) => (e: React.ChangeEvent<HTMLSelectElement>) => {
    const a: [string, string] = [...axes[name]]; a[i] = e.target.value; setAxes({ ...axes, [name]: a })
  }
  return (
    <div className="grid">
      <div className="card form">
        <label>Dataset
          <select value={name} onChange={e => { setName(e.target.value); setSurface('') }}>
            {Object.entries(list.data ?? {}).map(([k, v]) => <option key={k} value={k}>{k} ({v.kind}, {v.n_rows} rows)</option>)}
          </select>
        </label>
        {surfaces.length > 0 && <label>Surface
          <select value={surface} onChange={e => setSurface(e.target.value)}>
            <option value="">All surfaces</option>{surfaces.map(s => <option key={s}>{s}</option>)}
          </select>
        </label>}
        <label>x axis<select value={x} onChange={pick(0)}>{cols.map(c => <option key={c}>{c}</option>)}</select></label>
        <label>y axis<select value={y} onChange={pick(1)}>{cols.map(c => <option key={c}>{c}</option>)}</select></label>
        {ds.data && <p className="muted" style={{ fontSize: 12, margin: 0 }}>
          <strong>{ds.data.kind}</strong>. {ds.data.note}. Source: {ds.data.source}.</p>}
        {ds.isError && <p className="error" role="alert">{ds.error.message}</p>}
      </div>
      <div style={{ display: 'grid', gap: 16 }}>
        <div className="card">
          {ds.isPending ? <p className="muted">Loading…</p> :
            <Plot label={`${y} against ${x}, ${name} dataset, coloured by glycerol fraction`} data={traces}
              layout={{ hovermode: 'closest', xaxis: { title: { text: x }, type: LOG.has(x) ? 'log' : 'linear' }, yaxis: { title: { text: y }, type: LOG.has(y) ? 'log' : 'linear' } }} />}
          <p className="muted" style={{ fontSize: 12, margin: '4px 0 0' }}>{rows.length} rows shown.</p>
        </div>
        <div className="card" style={{ overflowX: 'auto' }}>
          <table>
            <thead><tr>{Object.keys(rows[0] ?? {}).map(c => <th key={c}>{c}</th>)}</tr></thead>
            <tbody>{rows.slice(0, 20).map((r, i) => <tr key={i}>{Object.values(r).map((v, j) =>
              <td key={j}>{typeof v === 'number' ? (Number.isInteger(v) ? v : v.toPrecision(4)) : v ?? '–'}</td>)}</tr>)}</tbody>
          </table>
          {rows.length > 20 && <p className="muted" style={{ fontSize: 12 }}>First 20 of {rows.length} rows.</p>}
        </div>
      </div>
    </div>
  )
}
