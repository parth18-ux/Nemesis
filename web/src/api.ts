// Typed client for the DI3 FastAPI service. Every call goes through req(), which turns API errors into readable messages.
export type Fluid = { D_mm: number; V: number; rho: number; mu: number; sigma: number }
export type Interval = { lower: number; upper: number; q: number; method: string }
export type Prediction = {
  beta_max: number; interval90: Interval; physics: Record<string, number>
  descriptors: { phi?: number; depth_um?: number; source?: string; theta_adv?: number }
  reliability: { status: 'within_validated_domain' | 'outside_validated_domain'; reasons: string[]; sd_percentile?: number | null }
  model: { name: string; version: string }
}
export type Surface = { phi: number; phi_sd: number; depth_um: number; source: string }

export class ApiError extends Error {}

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(path, init)
  const body = await r.json().catch(() => null)
  if (!r.ok) {
    const d = body?.detail
    const msg = Array.isArray(d) ? d.map((e: { loc: unknown[]; msg: string }) => `${e.loc.slice(1).join('.')}: ${e.msg}`).join('; ')
      : (d ?? body?.error ?? r.statusText)
    throw new ApiError(String(msg))
  }
  return body as T
}
const post = <T,>(path: string, data: unknown) =>
  req<T>(path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) })

export const api = {
  health: () => req<{ status: string; version: string; models: Record<string, string> }>('/api/health'),
  surfaces: () => req<Record<string, Surface>>('/api/surfaces'),
  predict: (p: Fluid & { surface: string; phi?: number; depth_um?: number }) => post<Prediction>('/api/predict', p),
  get: req, post,
}

// Fluids of the Može dataset (median properties), D0 and V are set by the user.
export const FLUIDS: Record<string, Omit<Fluid, 'D_mm' | 'V'>> = {
  'Water': { rho: 997.2, mu: 0.000944, sigma: 0.0725 },
  '20 wt% glycerol': { rho: 1045.2, mu: 0.001597, sigma: 0.0711 },
  '60 wt% glycerol': { rho: 1152.3, mu: 0.009137, sigma: 0.0676 },
  '78 wt% glycerol': { rho: 1199.3, mu: 0.036733, sigma: 0.0669 },
  '91 wt% glycerol': { rho: 1230.6, mu: 0.151242, sigma: 0.0658 },
}
