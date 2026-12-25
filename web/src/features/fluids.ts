// Input limits copied from di3/api/schemas.py (Fluid, CFDIn, WettabilityIn). The server validates again;
// these only stop obviously invalid requests and explain the units.
import type { Release } from '../api/types';

export interface Limit { min: number; max: number; minExclusive?: boolean; unit: string; label: string; step: number }

/** UI units: D in mm, mu in mPa s, sigma in mN/m (converted to SI for the API). */
export const LIMITS = {
  D_mm: { min: 0, max: 20, minExclusive: true, unit: 'mm', label: 'Drop diameter D₀', step: 0.01 },
  V: { min: 0, max: 20, minExclusive: true, unit: 'm/s', label: 'Impact velocity V', step: 0.01 },
  rho: { min: 0, max: 5000, minExclusive: true, unit: 'kg/m³', label: 'Density ρ', step: 1 },
  mu_mPas: { min: 0, max: 10000, minExclusive: true, unit: 'mPa·s', label: 'Dynamic viscosity μ', step: 0.01 },
  sigma_mNm: { min: 0, max: 1000, minExclusive: true, unit: 'mN/m', label: 'Surface tension σ', step: 0.1 },
} satisfies Record<string, Limit>;

export function check(v: number, l: Limit): string | null {
  if (!Number.isFinite(v)) return 'enter a number';
  if (l.minExclusive ? v <= l.min : v < l.min) return `must be ${l.minExclusive ? 'above' : 'at least'} ${l.min} ${l.unit}`;
  if (v > l.max) return `must be at most ${l.max} ${l.unit}`;
  return null;
}

export interface FluidUI { key: string; rho: number; mu_mPas: number; sigma_mNm: number }

/** Presets come from the frozen v2.1 release (the Može et al. fluids), never typed here. */
export function presets(release: Release | undefined): (FluidUI & { label: string })[] {
  if (!release) return [];
  return Object.entries(release.fluids).map(([g, f]) => ({
    key: g, label: g === '0' ? 'Water' : `${g} wt% glycerol`, rho: f.rho, mu_mPas: f.mu * 1000, sigma_mNm: f.sigma * 1000,
  }));
}

export const toSI = (f: { rho: number; mu_mPas: number; sigma_mNm: number }) => ({ rho: f.rho, mu: f.mu_mPas / 1000, sigma: f.sigma_mNm / 1000 });

/** Dimensionless groups for display while typing. The prediction itself always comes from the API. */
export function groups(D_mm: number, V: number, rho: number, mu: number, sigma: number) {
  const D = D_mm / 1000, Re = rho * V * D / mu, We = rho * V * V * D / sigma;
  return { Re, We, Oh: Math.sqrt(We) / Re };
}

export const MODEL_LABEL: Record<string, string> = {
  baseline: 'Baseline GP (Matérn 3/2)', matern52: 'Matérn 5/2 GP', structured: 'Structured interaction GP',
  physics_residual: 'Laan + residual GP', sem_gp: 'SEM CNN + GP', unified_laan: 'Unified + Laan (DI3)',
};

/** How each model is presented. Taken from the model cards and the v2.1 release notes: only the baseline is the
 *  selected, deployed default; the others are candidates or experimental. */
export const MODEL_EVIDENCE: Record<string, { level: EvidenceLevel; note: string }> = {
  baseline: { level: 'validated', note: 'Selected v2.1 release model (frozen). Validated within the Može et al. surfaces and fluids.' },
  matern52: { level: 'preliminary', note: 'v2.1 candidate, not selected: no significant gain over the baseline on held-out surfaces.' },
  structured: { level: 'preliminary', note: 'v2.1 candidate, not selected: no significant gain over the baseline on held-out surfaces.' },
  physics_residual: { level: 'preliminary', note: 'v2.1 candidate, not selected: lowest LOSO RMSE but the paired bootstrap interval includes zero.' },
  sem_gp: { level: 'experimental', note: 'Experimental: descriptors come from a CNN on SEM images; its interval excludes encoder uncertainty.' },
  unified_laan: { level: 'experimental', note: 'DI3 model on the Laan mean. The API lists it as experimental beside the frozen v2.1 release. Better on unseen fluids; not significantly better on unseen surfaces.' },
};

export type EvidenceLevel = 'validated' | 'preliminary' | 'experimental' | 'simulation' | 'unavailable';
