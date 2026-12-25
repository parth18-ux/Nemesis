import { describe, expect, it, vi } from 'vitest';
import { mockApi } from '../test/mockApi';
import { api, ApiError, parseError, request } from './client';

describe('API client', () => {
  it('returns data with the run id from the header and leaves empty query values out', async () => {
    const m = mockApi();
    const r = await api.predict({ D_mm: 2, V: 1, rho: 1, mu: 1, sigma: 1, surface: 'D200', model: 'baseline' });
    expect(r.runId).toBe('run1');
    await api.data({ surface: undefined, glycerol: 0, page: 2, per_page: 50 });
    expect(Object.fromEntries(m.calls[1].query)).toEqual({ glycerol: '0', page: '2', per_page: '50' });
  });

  it('turns validation errors into field messages', () => {
    const e = parseError(422, { error: 'invalid input', detail: [{ loc: ['body', 'D_mm'], msg: 'Input should be greater than 0' }] });
    expect(e.message).toBe('invalid input'); expect(e.detailText).toBe('D_mm: Input should be greater than 0');
  });

  it('never shows an HTML or non-JSON error page', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('<html>Traceback (most recent call last)</html>', { status: 500 })));
    await expect(request('/x')).rejects.toMatchObject({ status: 500, message: 'the server failed to answer' });
  });

  it('explains an oversized upload, an unreachable server and a timeout, and never retries', async () => {
    const f = vi.fn(async () => new Response('', { status: 413 })); vi.stubGlobal('fetch', f);
    await expect(request('/sem/measure', { form: new FormData() })).rejects.toThrow('too large');
    expect(f).toHaveBeenCalledTimes(1);
    const down = vi.fn(async () => { throw new TypeError('failed') }); vi.stubGlobal('fetch', down);
    await expect(request('/predict', { json: {} })).rejects.toThrow('could not reach the API');
    expect(down).toHaveBeenCalledTimes(1);
    mockApi({ 'GET /slow': () => new Promise(() => {}) });
    await expect(request('/slow', { timeoutMs: 20 })).rejects.toThrow(/no answer within/);
  });

  it('passes a caller cancellation through as an AbortError, not as an API error', async () => {
    mockApi({ 'GET /slow': () => new Promise(() => {}) });
    const c = new AbortController(); const p = request('/slow', { signal: c.signal }); c.abort();
    await expect(p).rejects.not.toBeInstanceOf(ApiError);
  });
});
