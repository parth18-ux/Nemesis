// Response and request shapes of the FastAPI app (di3/api/app.py, di3/api/schemas.py).
// Written from live responses of the real API; keep in step with schemas.py.

export type ModelKey = 'baseline' | 'matern52' | 'structured' | 'physics_residual' | 'sem_gp' | 'unified_laan';
export const V21_MODELS: ModelKey[] = ['baseline', 'matern52', 'structured', 'physics_residual', 'sem_gp'];
export const ALL_MODELS: ModelKey[] = [...V21_MODELS, 'unified_laan'];

export interface FluidIn { D_mm: number; V: number; rho: number; mu: number; sigma: number }

export interface ImpactIn extends FluidIn {
  surface: string;
  model?: ModelKey;
  // v2.1 custom surface
  spacing?: number; depth?: number; phi?: number; texvol?: number;
  // unified_laan custom surface
  phi_sd?: number; depth_um?: number; theta_adv?: number;
}

export interface Physics { Re: number; We: number; Oh: number; P?: number; Ca?: number; phi?: number; texvol?: number; beta_pasandideh_fard?: number }

/** Frozen v2.1 predictor answer (baseline, matern52, structured, physics_residual, sem_gp). */
export interface V21Prediction {
  model_version: string; model: string; beta_max: number; point_estimator: string;
  interval: { lower: number; upper: number; nominal_level: number; method: string };
  wide_band: { lower: number; upper: number; method: string };
  mu_log: number; sd_log: number; physics: Physics;
  reliability: { status: 'within_measured_support' | 'extrapolation' | 'experimental'; reasons: string[]; ood_percentile: number };
}

/** DI3 service answer (unified_laan, wettability). */
export interface DI3Prediction {
  beta_max: number;
  interval90: { lower: number; upper: number; q: number; method: string };
  physics: Physics;
  descriptors: Record<string, number | string | null>;
  reliability: { status: 'within_validated_domain' | 'outside_validated_domain'; reasons: string[]; sd_percentile?: number };
  model: { name: string; version: string };
}

export type Prediction = V21Prediction | DI3Prediction;
/** /api/compare replaces each answer's `model` with the model key. */
export type ComparedPrediction = (V21Prediction | Omit<DI3Prediction, 'model'>) & { model: ModelKey };

export interface CurvePoint { V: number; beta_max: number; lower: number; upper: number; within: boolean }

export interface Services {
  cfd: { available: boolean; reason: string | null };
  runs: { storage: 'local' | 'ephemeral'; note: string };
  uploads: { max_bytes: number; note: string };
}
export interface Health { status: string; version: string; models: Record<string, string>; services?: Services }

export interface ModelCard {
  name: string; version: string; created: string; code_commit: string; role: string; target?: string;
  experiment?: string; training_data?: string; support: Record<string, [number, number]>;
  q?: number; q_fluid?: Record<string, number>; q_rule?: string; score_rule?: string;
  evidence: Record<string, unknown>; limitations: string[];
  surface_descriptors?: Record<string, SurfaceDescriptor>;
}
export type Models = Record<'unified' | 'reliability' | 'wettability', ModelCard>;

export interface SurfaceDescriptor { phi: number; phi_sd: number; depth_um: number; source: string }

export interface ReleaseCandidate { label: string; refh?: { rmse: number; coverage: number; mean_width: number }; [k: string]: unknown }
export interface Release {
  version: string; selected: string; candidates: Record<string, ReleaseCandidate>;
  surfaces: Record<string, { spacing: number; depth: number; phi: number; texvol: number }>;
  fluids: Record<string, { rho: number; mu: number; sigma: number }>;
  fluid_preset_note?: string; support: Record<string, [number, number]>; interval_method?: unknown; [k: string]: unknown;
}
export interface Metadata { version: string; default_model: string; release: Release; experimental: Record<string, { name: string; version: string }> }

export interface Phenomenon {
  key: string; label: string; status: number; status_text: string; rheology: string[]; model: string | null;
  data: string[]; evidence: string[]; limits: string; needs?: string[]; [k: string]: unknown;
}
export interface RegistryDataset { kind: string; ref: string; fluids: string; surfaces: string; path: string }
export interface PhenomenaResponse { status_levels: Record<string, string>; phenomena: Phenomenon[]; datasets: Record<string, RegistryDataset> }
export type RouteResponse =
  | (Phenomenon & { ok: true; requested_rheology: string; simulated_only: boolean })
  | { ok: false; phenomenon: string; rheology: string; status: number; status_text: string; reason: string };

export interface DatasetInfo { kind: string; source: string; note: string; n_rows: number; settings?: Record<string, unknown> }
export type DatasetName = 'moze' | 'panjan' | 'loso' | 'cfd';
export type Row = Record<string, string | number | null>;
export interface DatasetRows extends DatasetInfo { dataset: DatasetName; rows: Row[] }
export interface PagedRows { total: number; page: number; per_page: number; rows: Row[] }

export interface RankRow { surface: string; beta_max: number; interval90: DI3Prediction['interval90']; reliability: DI3Prediction['reliability']['status'] }
export interface DesignRow {
  depth_family: string; depth_um: number; spacing_um: number; phi_interpolated: number; beta_per_fluid: number[];
  mean_interval_width: number; score: number; outside_validated_domain: boolean; note: string;
}
export interface RecommendRow { design: string; depth_family: string; spacing_um: number; phi_interpolated: number; variance_reduction_pct: number; per_cost: number }

export interface InverseRow { surface: string; V: number; reached: boolean; beta_max: number; interval: V21Prediction['interval']; reliability: V21Prediction['reliability'] }

export interface SemResult {
  phi: number; phi_sd: number; um_per_px: number; pitch_um: number | null; width_um: number | null;
  warning: string; image_px?: [number, number]; mask_png?: string;
}

export interface CFDIn extends FluidIn { theta: number; theta_rec?: number; ln_ratio: number; level: number; t_end: number }
export interface CFDResult { beta_max: number; t_max: number; Re: number; We: number; kind: 'simulated'; series: { t: number[]; D_D0: number[] }; time_unit: string; solver: string }

export type RunKind = 'predict' | 'curve' | 'wettability' | 'compare' | 'rank' | 'design' | 'inverse' | 'recommend' | 'sem' | 'cfd';
export interface Run {
  id: string; kind: RunKind; params: Record<string, unknown>; status: 'queued' | 'running' | 'done' | 'failed';
  result: unknown; error: string | null; created: number; updated: number;
}

type AnyPrediction = Prediction | ComparedPrediction;
export function isV21(p: AnyPrediction): p is V21Prediction { return 'interval' in p }
export function intervalOf(p: AnyPrediction) { return 'interval' in p ? p.interval : p.interval90 }
export function withinDomain(p: Pick<AnyPrediction, 'reliability'>) {
  const s = p.reliability.status; return s === 'within_measured_support' || s === 'within_validated_domain';
}
