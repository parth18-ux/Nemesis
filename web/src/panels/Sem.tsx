import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { ApiError } from '../api'

type SemOut = { phi: number; phi_sd: number; um_per_px: number; pitch_um: number | null; width_um: number | null; warning: string }

export default function Sem() {
  const [file, setFile] = useState<File | null>(null)
  const [scale, setScale] = useState<'magnification' | 'um_per_px'>('magnification')
  const [value, setValue] = useState(100)
  const [spacing, setSpacing] = useState<number | ''>('')
  const [crop, setCrop] = useState(0)
  const run = useMutation({
    mutationFn: async () => {
      const fd = new FormData(); fd.append('file', file!); fd.append(scale, String(value)); fd.append('crop_bottom_px', String(crop))
      if (spacing !== '') fd.append('spacing_um', String(spacing))
      const r = await fetch('/api/sem/measure', { method: 'POST', body: fd }); const b = await r.json()
      if (!r.ok) throw new ApiError(typeof b.detail === 'string' ? b.detail : (b.detail ?? []).map((e: { msg: string }) => e.msg).join('; ') || b.error)
      return b as SemOut
    },
  })
  return (
    <div className="grid">
      <form className="card form" onSubmit={e => { e.preventDefault(); run.mutate() }}>
        <label>SEM image (TIFF, PNG or JPG, up to 30 MB)<input type="file" accept=".tif,.tiff,.png,.jpg,.jpeg" onChange={e => setFile(e.target.files?.[0] ?? null)} /></label>
        <label>Scale given as
          <select value={scale} onChange={e => setScale(e.target.value as typeof scale)}>
            <option value="magnification">Magnification (Može instrument)</option><option value="um_per_px">µm per pixel</option>
          </select>
        </label>
        <label>{scale === 'magnification' ? 'Magnification (×)' : 'µm per pixel'}<input type="number" step="any" value={value} onChange={e => setValue(e.target.valueAsNumber)} /></label>
        <label>Nominal channel pitch (µm, optional)<input type="number" step="any" value={spacing} onChange={e => setSpacing(e.target.value === '' ? '' : e.target.valueAsNumber)} /></label>
        <label>Crop bottom rows (annotation bar, px)<input type="number" min="0" value={crop} onChange={e => setCrop(e.target.valueAsNumber || 0)} /></label>
        <p className="muted" style={{ fontSize: 12, margin: 0 }}>Original Može TIFFs (2560 × 2048): crop 168 px.</p>
        <button className="btn" disabled={!file || run.isPending}>{run.isPending ? 'Measuring…' : 'Measure surface'}</button>
        {run.isError && <p className="error" role="alert">{run.error.message}</p>}
      </form>
      {run.data ? <div className="card">
        <div className="muted">Plateau fraction φ (smooth, untextured area)</div>
        <div className="hero">{run.data.phi.toFixed(3)} <span style={{ fontSize: 18 }} className="muted">± {run.data.phi_sd.toFixed(3)}</span></div>
        <table><tbody>
          <tr><th>Pixel size</th><td>{run.data.um_per_px.toFixed(4)} µm/px</td></tr>
          <tr><th>Measured pitch</th><td>{run.data.pitch_um ? `${run.data.pitch_um.toFixed(1)} µm` : 'not measured (needs a nominal pitch and at least 3 periods in view)'}</td></tr>
          <tr><th>Implied laser band width</th><td>{run.data.width_um ? `${run.data.width_um.toFixed(1)} µm` : '–'}</td></tr>
        </tbody></table>
        <p className="warn" role="note">⚠ {run.data.warning}</p>
        <p className="muted">Use this φ with surface “Custom” in the Predict panel. ± is the spread over the 9 fixed window and threshold settings.</p>
      </div> : <div className="card muted">Upload one SEM view. The reader measures the laser affected area from the local intensity gradient with settings fixed on the Može images; no impact data are used.</div>}
    </div>
  )
}
