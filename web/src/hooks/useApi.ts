import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiError, isAbort, type Result } from '../api/client';

// Read-only GETs are cached for the session and shared between components, so a page that needs /api/models
// three times asks once. Failed reads are not cached.
const cache = new Map<string, Promise<Result<unknown>>>();

export interface Query<T> { data?: T; error?: ApiError; loading: boolean; reload: () => void }

export function useQuery<T>(key: string | null, fn: (signal: AbortSignal) => Promise<Result<T>>, { cached = true } = {}): Query<T> {
  const [state, set] = useState<{ data?: T; error?: ApiError; loading: boolean }>({ loading: key !== null });
  const [nonce, setNonce] = useState(0);
  const fnRef = useRef(fn); fnRef.current = fn;
  useEffect(() => {
    if (key === null) { set({ loading: false }); return }
    const ctl = new AbortController(); let live = true;
    let p = cached && nonce === 0 ? cache.get(key) as Promise<Result<T>> | undefined : undefined;
    if (!p) {
      // a shared (cached) request must not be cancelled by one unmounting component
      p = fnRef.current(cached ? new AbortController().signal : ctl.signal);
      if (cached) { cache.set(key, p); p.catch(() => cache.delete(key)) }
    }
    set(s => ({ data: s.data, loading: true }));
    p.then(r => { if (live) set({ data: r.data, loading: false }) },
      e => { if (live && !isAbort(e)) set({ error: toApiError(e), loading: false }) });
    return () => { live = false; ctl.abort() };
  }, [key, nonce, cached]);
  const reload = useCallback(() => { if (key) cache.delete(key); setNonce(n => n + 1) }, [key]);
  return { ...state, reload };
}

export function toApiError(e: unknown): ApiError {
  return e instanceof ApiError ? e : new ApiError(0, e instanceof Error ? e.message : 'unexpected error');
}

export interface Action<A extends unknown[], T> {
  run: (...args: A) => Promise<Result<T> | undefined>;
  /** `args` are the inputs that produced `data`: label results with these, never with the live form state. */
  data?: T; args?: A; runId?: string; error?: ApiError; busy: boolean; reset: () => void;
}

/** A user-triggered request (prediction, measurement, job). A new call cancels the one in flight, so the answer on
 *  screen always matches the latest inputs; callers disable their submit button while busy to avoid duplicate runs. */
export function useAction<A extends unknown[], T>(fn: (signal: AbortSignal, ...args: A) => Promise<Result<T>>): Action<A, T> {
  const [s, set] = useState<{ data?: T; args?: A; runId?: string; error?: ApiError; busy: boolean }>({ busy: false });
  const ctl = useRef<AbortController | null>(null);
  const fnRef = useRef(fn); fnRef.current = fn;
  useEffect(() => () => ctl.current?.abort(), []);
  const run = useCallback(async (...args: A) => {
    ctl.current?.abort(); const c = new AbortController(); ctl.current = c;
    set(p => ({ data: p.data, args: p.args, runId: p.runId, busy: true }));
    try {
      const r = await fnRef.current(c.signal, ...args);
      if (ctl.current === c) set({ data: r.data, args, runId: r.runId, busy: false });
      return r;
    } catch (e) {
      if (isAbort(e)) return undefined;
      if (ctl.current === c) set({ error: toApiError(e), busy: false });
      return undefined;
    }
  }, []);
  const reset = useCallback(() => { ctl.current?.abort(); set({ busy: false }) }, []);
  return { ...s, run, reset };
}

/** Value that only updates after `ms` without change (live sliders call the API at most this often). */
export function useDebounced<T>(value: T, ms = 300): T {
  const [v, setV] = useState(value);
  useEffect(() => { const t = setTimeout(() => setV(value), ms); return () => clearTimeout(t) }, [value, ms]);
  return v;
}
