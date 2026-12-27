// The one place the web app talks to the backend. Same origin /api by default, so the Vercel rewrite and the
// local FastAPI static mount both work; VITE_API_BASE overrides it for a separate API host.
import type {
  CFDIn, CurvePoint, ComparedPrediction, DI3Prediction, DatasetInfo, DatasetName, DatasetRows, DesignRow, FluidIn, Health, ImpactIn, InverseRow, Leaderboard, Metadata, ModelKey,
  Models, PagedRows, PhenomenaResponse, Prediction, Programme, RankRow, RecommendRow, RouteResponse, Run, RunKind, SemResult, Split, SurfaceDescriptor, Validation, ValidationIndex,
} from './types';

export const API_BASE = (import.meta.env.VITE_API_BASE as string | undefined)?.replace(/\/$/, '') ?? '/api';

export interface FieldError { loc: (string | number)[]; msg: string }

export class ApiError extends Error {
  constructor(public status: number, message: string, public fields: FieldError[] = [], public requestId?: string) { super(message) }
  /** Human sentence: "D_mm: Input should be greater than 0". */
  get detailText() { return this.fields.map(f => `${f.loc.filter(x => x !== 'body').join('.')}: ${f.msg}`).join('; ') }
}

export interface Result<T> { data: T; runId?: string; requestId?: string }

interface Opts { method?: 'GET' | 'POST'; json?: unknown; form?: FormData; signal?: AbortSignal; timeoutMs?: number; query?: Record<string, string | number | boolean | undefined | null> }

const DEFAULT_TIMEOUT = 30_000;

function url(path: string, query?: Opts['query']) {
  const q = query ? Object.entries(query).filter(([, v]) => v !== undefined && v !== null && v !== '') : [];
  return API_BASE + path + (q.length ? '?' + new URLSearchParams(q.map(([k, v]) => [k, String(v)])).toString() : '');
}

/** Turn any FastAPI error body into one message plus field errors. Never shows a stack trace. */
export function parseError(status: number, body: unknown, requestId?: string): ApiError {
  const b = (body && typeof body === 'object' ? body : {}) as Record<string, unknown>;
  const d = b.detail;
  if (Array.isArray(d)) {
    const fields = d.filter((x): x is FieldError => !!x && typeof x === 'object' && 'msg' in x).map(x => ({ loc: x.loc ?? [], msg: String(x.msg) }));
    return new ApiError(status, typeof b.error === 'string' ? b.error : 'invalid input', fields, requestId);
  }
  const msg = typeof d === 'string' ? d : typeof b.error === 'string' ? b.error
    : status === 413 ? 'request too large for this server'
    : status === 404 ? 'not found'
    : status >= 500 ? 'the server failed to answer' : `request failed (HTTP ${status})`;
  return new ApiError(status, msg, [], requestId ?? (typeof b.request_id === 'string' ? b.request_id : undefined));
}

export async function request<T>(path: string, o: Opts = {}): Promise<Result<T>> {
  // one controller for both reasons to stop (AbortSignal.any is missing in Safari before 17.4)
  const ctl = new AbortController(), cancel = () => ctl.abort(), ms = o.timeoutMs ?? DEFAULT_TIMEOUT;
  let late = false; const timer = setTimeout(() => { late = true; ctl.abort() }, ms);
  if (o.signal?.aborted) cancel(); else o.signal?.addEventListener('abort', cancel, { once: true });
  const init: RequestInit = { method: o.method ?? (o.json !== undefined || o.form ? 'POST' : 'GET'), signal: ctl.signal, headers: { accept: 'application/json' } };
  if (o.json !== undefined) { init.body = JSON.stringify(o.json); (init.headers as Record<string, string>)['content-type'] = 'application/json' }
  if (o.form) init.body = o.form;
  let res: Response, text: string;
  try { res = await fetch(url(path, o.query), init); text = await res.text() }
  catch (e) {
    if (o.signal?.aborted) throw e; // superseded by a newer request: callers ignore AbortError
    if (late) throw new ApiError(0, `no answer within ${Math.round(ms / 1000)} s (the server may be starting up; try again)`);
    throw new ApiError(0, 'could not reach the API (network error or server offline)');
  } finally { clearTimeout(timer); o.signal?.removeEventListener('abort', cancel) }
  const requestId = res.headers.get('x-request-id') ?? undefined, runId = res.headers.get('x-run-id') ?? undefined;
  let body: unknown = null;
  try { body = text ? JSON.parse(text) : null } catch { if (res.ok) throw new ApiError(res.status, 'the API answered with something that is not JSON', [], requestId) }
  if (!res.ok) throw parseError(res.status, body, requestId);
  return { data: body as T, runId, requestId };
}

export const isAbort = (e: unknown) => e instanceof DOMException && e.name === 'AbortError';

type S = { signal?: AbortSignal };

export const api = {
  health: (o: S = {}) => request<Health>('/health', { ...o, timeoutMs: 45_000 }),
  models: (o: S = {}) => request<Models>('/models', o),
  surfaces: (o: S = {}) => request<Record<string, SurfaceDescriptor>>('/surfaces', o),
  metadata: (o: S = {}) => request<Metadata>('/metadata', { ...o, timeoutMs: 45_000 }),
  predict: (body: ImpactIn, o: S = {}) => request<Prediction>('/predict', { ...o, json: body }),
  compare: (body: ImpactIn & { models: ModelKey[] }, o: S = {}) => request<ComparedPrediction[]>('/compare', { ...o, json: body, timeoutMs: 60_000 }),
  curve: (body: ImpactIn & { V_min: number; V_max: number; n: number }, o: S = {}) => request<CurvePoint[]>('/predict/curve', { ...o, json: body, timeoutMs: 60_000 }),
  wettability: (body: FluidIn & { theta_adv: number }, o: S = {}) => request<DI3Prediction>('/wettability/predict', { ...o, json: body }),
  rank: (body: { D_mm: number; V: number; rho: number; mu: number; sigma: number; surfaces?: string[]; objective: 'max' | 'min' | 'target'; target: number }, o: S = {}) =>
    request<RankRow[]>('/rank', { ...o, json: body }),
  design: (body: { fluids: { rho: number; mu: number; sigma: number }[]; V: number; D_mm: number; objective: 'max' | 'min' | 'target'; target: number; robust: boolean }, o: S = {}) =>
    request<DesignRow[]>('/design', { ...o, json: body, timeoutMs: 60_000 }),
  inverse: (body: { D_mm: number; rho: number; mu: number; sigma: number; target: number; include_refh: boolean }, o: S = {}) => request<InverseRow[]>('/inverse', { ...o, json: body, timeoutMs: 60_000 }),
  recommend: (body: { n: number; cost: Partial<Record<'D' | 'S', number>> }, o: S = {}) => request<RecommendRow[]>('/recommend', { ...o, json: body, timeoutMs: 60_000 }),
  phenomena: (o: S = {}) => request<PhenomenaResponse>('/phenomena', o),
  route: (phenomenon: string, rheology: string, o: S = {}) => request<RouteResponse>('/route', { ...o, query: { phenomenon, rheology } }),
  result: <T = unknown>(name: string, o: S = {}) => request<T>(`/results/${encodeURIComponent(name)}`, o),
  data: (q: { surface?: string; glycerol?: number; split?: 'textured' | 'REF-H'; sort?: string; desc?: boolean; page: number; per_page: number }, o: S = {}) =>
    request<PagedRows>('/data', { ...o, query: q }),
  datasets: (o: S = {}) => request<Record<DatasetName, DatasetInfo>>('/datasets', { ...o, timeoutMs: 45_000 }),
  dataset: (name: DatasetName, q: { surface?: string; gly?: number } = {}, o: S = {}) => request<DatasetRows>(`/data/${name}`, { ...o, query: q }),
  semMeasure: (form: FormData, o: S = {}) => request<SemResult>('/sem/measure', { ...o, form, timeoutMs: 90_000 }),
  cfdSubmit: (body: CFDIn, o: S = {}) => request<{ id: string; status: Run['status']; Re: number; We: number }>('/cfd/jobs', { ...o, json: body }),
  cfdJobs: (o: S = {}) => request<Run[]>('/cfd/jobs', o),
  validationIndex: (o: S = {}) => request<ValidationIndex>('/validation', { ...o, timeoutMs: 45_000 }),
  validation: (split: Split, model?: string, o: S = {}) => request<Validation>(`/validation/${split}`, { ...o, query: { model } }),
  leaderboard: (o: S = {}) => request<Leaderboard>('/leaderboard', { ...o, timeoutMs: 45_000 }),
  programme: (o: S = {}) => request<Programme>('/programme', { ...o, timeoutMs: 45_000 }),
  runs: (q: { kind?: RunKind; limit?: number } = {}, o: S = {}) => request<Run[]>('/runs', { ...o, query: q }),
  run: (id: string, o: S = {}) => request<Run>(`/runs/${encodeURIComponent(id)}`, o),
};
