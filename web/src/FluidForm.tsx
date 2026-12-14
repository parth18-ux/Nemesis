import { FLUIDS, type Fluid } from './api'

// Shared fluid and impact inputs. Choosing a named fluid fills rho, mu, sigma; "Custom" exposes them.
export type FluidState = Fluid & { name: string }
export const DEFAULT_FLUID: FluidState = { name: 'Water', D_mm: 2.4, V: 1.2, ...FLUIDS['Water'] }

export function FluidForm({ value, onChange }: { value: FluidState; onChange: (f: FluidState) => void }) {
  const num = (k: keyof Fluid) => (e: React.ChangeEvent<HTMLInputElement>) => onChange({ ...value, [k]: e.target.valueAsNumber })
  return (
    <>
      <label>Fluid
        <select value={value.name} onChange={e => onChange({ ...value, name: e.target.value, ...(FLUIDS[e.target.value] ?? {}) })}>
          {[...Object.keys(FLUIDS), 'Custom'].map(n => <option key={n}>{n}</option>)}
        </select>
      </label>
      <label>Drop diameter D0 (mm)<input type="number" step="0.01" value={value.D_mm} onChange={num('D_mm')} /></label>
      <label>Impact speed V (m/s)<input type="number" step="0.01" value={value.V} onChange={num('V')} /></label>
      {value.name === 'Custom' && <>
        <label>Density (kg/m³)<input type="number" value={value.rho} onChange={num('rho')} /></label>
        <label>Viscosity (Pa·s)<input type="number" step="0.0001" value={value.mu} onChange={num('mu')} /></label>
        <label>Surface tension (N/m)<input type="number" step="0.001" value={value.sigma} onChange={num('sigma')} /></label>
      </>}
    </>
  )
}
export const fluidOf = ({ D_mm, V, rho, mu, sigma }: FluidState): Fluid => ({ D_mm, V, rho, mu, sigma })
