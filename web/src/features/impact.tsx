import { useEffect, useMemo, useState } from 'react';
import { api } from '../api/client';
import type { ImpactIn, ModelKey } from '../api/types';
import { NumberField, SelectField, Slider } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { sig } from '../utils/format';
import { check, groups, LIMITS, presets, toSI } from './fluids';

export interface ImpactState {
  fluid: string; D_mm: number; V: number; rho: number; mu_mPas: number; sigma_mNm: number; surface: string;
  // custom surface: v2.1 needs spacing, depth, phi, texvol; the unified model needs phi and depth_um
  spacing: number; depth: number; phi: number; texvol: number; phi_sd: number;
}

export const DEFAULT_IMPACT: ImpactState = {
  fluid: '0', D_mm: 2.5, V: 1.2, rho: 997.2375, mu_mPas: 0.943923, sigma_mNm: 72.46, surface: 'D200',
  spacing: 300, depth: 25, phi: 0.45, texvol: 13.75, phi_sd: 0,
};

const KEY = 'impact';
/** Impact inputs shared between the prediction lab, comparison and wettability pages (kept for the session). */
export function useImpact(initial?: Partial<ImpactState>) {
  const [s, set] = useState<ImpactState>(() => {
    try { return { ...DEFAULT_IMPACT, ...JSON.parse(sessionStorage.getItem(KEY) ?? '{}'), ...initial } } catch { return { ...DEFAULT_IMPACT, ...initial } }
  });
  useEffect(() => { sessionStorage.setItem(KEY, JSON.stringify(s)) }, [s]);
  return [s, (p: Partial<ImpactState>) => set(x => ({ ...x, ...p }))] as const;
}

/** Put the inputs of a stored prediction back into the prediction lab. */
export function saveImpact(b: ImpactIn) {
  const v: ImpactState = { ...DEFAULT_IMPACT, fluid: 'custom', D_mm: b.D_mm, V: b.V, rho: b.rho, mu_mPas: +(b.mu * 1000).toPrecision(10), sigma_mNm: +(b.sigma * 1000).toPrecision(10), surface: b.surface };
  for (const k of ['spacing', 'phi', 'texvol', 'phi_sd'] as const) if (b[k] !== undefined) v[k] = b[k]!;
  v.depth = b.depth_um ?? b.depth ?? v.depth;
  sessionStorage.setItem(KEY, JSON.stringify(v));
}

export function useReference() {
  const meta = useQuery('metadata', sg => api.metadata({ signal: sg }));
  const surf = useQuery('surfaces', sg => api.surfaces({ signal: sg }));
  return { meta, surf, release: meta.data?.release, fluids: presets(meta.data?.release) };
}

export function impactErrors(s: ImpactState, model: ModelKey): string[] {
  const e: string[] = [];
  for (const [k, l] of [['D_mm', LIMITS.D_mm], ['V', LIMITS.V], ['rho', LIMITS.rho], ['mu_mPas', LIMITS.mu_mPas], ['sigma_mNm', LIMITS.sigma_mNm]] as const) {
    const m = check(s[k], l); if (m) e.push(`${l.label} ${m}`);
  }
  if (s.surface === 'custom') {
    if (!(s.phi >= 0 && s.phi <= 1)) e.push('plateau fraction φ must be between 0 and 1');
    if (!(s.depth >= 0 && s.depth <= 1000)) e.push('channel depth must be between 0 and 1000 µm');
    if (model !== 'unified_laan' && !(s.spacing > 0)) e.push('spacing must be above 0 µm');
    if (model !== 'unified_laan' && !(s.texvol >= 0)) e.push('texture volume must be at least 0');
  }
  return e;
}

export function toImpact(s: ImpactState, model: ModelKey): ImpactIn {
  const b: ImpactIn = { D_mm: s.D_mm, V: s.V, ...toSI(s), surface: s.surface, model };
  if (s.surface === 'custom') {
    if (model === 'unified_laan') Object.assign(b, { phi: s.phi, depth_um: s.depth, phi_sd: s.phi_sd });
    else Object.assign(b, { spacing: s.spacing, depth: s.depth, phi: s.phi, texvol: s.texvol });
  }
  return b;
}

export function FluidFields({ s, set, fluids }: { s: ImpactState; set: (p: Partial<ImpactState>) => void; fluids: ReturnType<typeof presets> }) {
  const custom = s.fluid === 'custom';
  return (
    <fieldset className="fields">
      <legend>Fluid</legend>
      <SelectField label="Fluid preset" value={s.fluid} onChange={v => {
        const f = fluids.find(x => x.key === v); set(f ? { fluid: v, rho: f.rho, mu_mPas: f.mu_mPas, sigma_mNm: f.sigma_mNm } : { fluid: v });
      }} hint={custom ? 'Custom properties. Outside the training fluids the reliability check will say so.' : 'Properties of the Može et al. fluids (frozen v2.1 release).'}>
        {fluids.map(f => <option key={f.key} value={f.key}>{f.label}</option>)}
        <option value="custom">Custom fluid</option>
      </SelectField>
      <div className="fields two">
        <NumberField label="ρ" limit={LIMITS.rho} value={s.rho} onChange={v => set({ rho: v, fluid: 'custom' })} />
        <NumberField label="μ" limit={LIMITS.mu_mPas} value={s.mu_mPas} onChange={v => set({ mu_mPas: v, fluid: 'custom' })} />
        <NumberField label="σ" limit={LIMITS.sigma_mNm} value={s.sigma_mNm} onChange={v => set({ sigma_mNm: v, fluid: 'custom' })} />
      </div>
    </fieldset>
  );
}

export function ImpactFields({ s, set, support }: { s: ImpactState; set: (p: Partial<ImpactState>) => void; support?: Record<string, [number, number]> }) {
  const v = support?.V, d = support?.D;
  return (
    <fieldset className="fields">
      <legend>Impact</legend>
      <div className="field">
        <label htmlFor="v-slider"><span>{LIMITS.V.label}</span>{' '}<span className="unit">{sig(s.V, 3)} m/s</span></label>
        <Slider id="v-slider" min={0.3} max={2.5} step={0.01} value={Number.isFinite(s.V) ? s.V : 1} onChange={V => set({ V })} />
      </div>
      <div className="fields two">
        <NumberField label="V" limit={LIMITS.V} value={s.V} onChange={V => set({ V })} />
        <NumberField label="D₀" limit={LIMITS.D_mm} value={s.D_mm} onChange={D_mm => set({ D_mm })} />
      </div>
      {v && d && <div className="hint xs faint">Measured training range: V {sig(v[0], 3)} to {sig(v[1], 3)} m/s, D₀ {sig(d[0] * 1000, 3)} to {sig(d[1] * 1000, 3)} mm.</div>}
    </fieldset>
  );
}

export function SurfaceFields({ s, set, names, model }: { s: ImpactState; set: (p: Partial<ImpactState>) => void; names: string[]; model: ModelKey }) {
  const custom = s.surface === 'custom';
  return (
    <fieldset className="fields">
      <legend>Surface</legend>
      <SelectField label="Surface" value={s.surface} onChange={surface => set({ surface })}
        hint={custom ? 'Custom descriptors are not independently validated.' : s.surface === 'REF-H' ? 'Smooth hydrophobic plate: never used in training; intervals under-cover here.' : 'Laser textured aluminium (D: 25 µm deep, S: 6 µm deep; number = spacing in µm).'}>
        {names.map(n => <option key={n} value={n}>{n}</option>)}
        <option value="custom">Custom surface</option>
      </SelectField>
      {custom && (
        <div className="fields two">
          <NumberField label="Plateau fraction φ" unit="0 to 1" value={s.phi} step={0.01} onChange={phi => set({ phi })} />
          <NumberField label="Channel depth" unit="µm" value={s.depth} onChange={depth => set({ depth })} />
          {model === 'unified_laan'
            ? <NumberField label="φ uncertainty (SD)" unit="0 to 1" value={s.phi_sd} step={0.01} onChange={phi_sd => set({ phi_sd })} />
            : <>
              <NumberField label="Spacing" unit="µm" value={s.spacing} onChange={spacing => set({ spacing })} />
              <NumberField label="Texture volume" unit="µm" value={s.texvol} hint="(1 − φ) × depth" onChange={texvol => set({ texvol })} />
            </>}
        </div>
      )}
    </fieldset>
  );
}

export function LiveGroups({ s }: { s: ImpactState }) {
  const g = useMemo(() => { const f = toSI(s); return groups(s.D_mm, s.V, f.rho, f.mu, f.sigma) }, [s]);
  return <div className="xs faint mono">Re {sig(g.Re)} · We {sig(g.We)} · Oh {sig(g.Oh)} <span className="faint">(the API recomputes these)</span></div>;
}

export interface Measured { row_id: number; D: number; V: number; beta: number; tc: number; eta: number }
/** Measured impacts on this surface with this fluid (Može et al.). Only a fluid preset has a match; nothing is interpolated. */
export function useMeasured(surface?: string, fluid?: string) {
  const ok = !!surface && surface !== 'custom' && !!fluid && fluid !== 'custom';
  return useQuery<Measured[]>(ok ? `measured:${surface}:${fluid}` : null, async signal => {
    const r = await api.data({ surface, glycerol: Number(fluid), sort: 'V', page: 1, per_page: 500 }, { signal });
    return { ...r, data: r.data.rows as unknown as Measured[] };
  });
}

/** The preset whose properties were sent, so results stay tied to their own inputs. */
export const fluidOf = (b: ImpactIn, fluids: ReturnType<typeof presets>) => fluids.find(f => Math.abs(f.mu_mPas / 1000 - b.mu) < 1e-9 && Math.abs(f.rho - b.rho) < 1e-6 && Math.abs(f.sigma_mNm / 1000 - b.sigma) < 1e-9);
