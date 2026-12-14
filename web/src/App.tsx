import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from './api'
import Predict from './panels/Predict'
import Sem from './panels/Sem'
import Cfd from './panels/Cfd'
import Design from './panels/Design'
import Data from './panels/Data'
import Runs from './panels/Runs'

const PANELS = ['Predict', 'SEM', 'CFD', 'Design', 'Data', 'Runs'] as const
type Panel = (typeof PANELS)[number]

export default function App() {
  const [panel, setPanel] = useState<Panel>('Predict')
  const health = useQuery({ queryKey: ['health'], queryFn: api.health })
  return (
    <div className="app">
      <aside className="nav">
        <div className="brand">Droplet<br />Intelligence</div>
        <nav aria-label="Panels">
          {PANELS.map(p => (
            <button key={p} className={p === panel ? 'active' : ''} aria-current={p === panel ? 'page' : undefined} onClick={() => setPanel(p)}>{p}</button>
          ))}
        </nav>
        <div className="status" role="status">
          {health.isPending ? 'Connecting…' : health.isError ? <span className="bad">API offline</span>
            : <span className="ok">API {health.data.version} · models {Object.values(health.data.models)[0]}</span>}
        </div>
      </aside>
      <main className="main">
        <h1>{panel}</h1>
        {panel === 'Predict' ? <Predict /> : panel === 'SEM' ? <Sem /> : panel === 'CFD' ? <Cfd /> : panel === 'Design' ? <Design /> : panel === 'Data' ? <Data /> : <Runs />}
      </main>
    </div>
  )
}
