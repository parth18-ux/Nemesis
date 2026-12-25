import { act, renderHook, waitFor } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { ApiError, type Result } from '../api/client';
import { useAction, useQuery } from './useApi';

it('shares one request between components that read the same thing, and does not cache a failure', async () => {
  let ok = false;
  const fn = vi.fn(async (): Promise<Result<number>> => { if (!ok) throw new ApiError(500, 'down'); return { data: 7 } });
  const a = renderHook(() => useQuery('k', fn)); renderHook(() => useQuery('k', fn));
  await waitFor(() => expect(a.result.current.error?.message).toBe('down'));
  expect(fn).toHaveBeenCalledTimes(1);
  ok = true; act(() => a.result.current.reload());
  await waitFor(() => expect(a.result.current.data).toBe(7));
  const b = renderHook(() => useQuery('k', fn)); await waitFor(() => expect(b.result.current.data).toBe(7));
});

it('keeps only the latest answer and labels it with the inputs that produced it', async () => {
  const gate: Record<string, (v: string) => void> = {};
  const h = renderHook(() => useAction((_s, x: string) => new Promise<Result<string>>(r => { gate[x] = v => r({ data: v }) })));
  act(() => { h.result.current.run('old') }); act(() => { h.result.current.run('new') });
  await act(async () => { gate.new('N'); gate.old('O') });
  expect(h.result.current).toMatchObject({ data: 'N', args: ['new'], busy: false });
});

it('drops the previous result when the next request fails', async () => {
  let fail = false;
  const h = renderHook(() => useAction(async () => { if (fail) throw new ApiError(422, 'bad'); return { data: 1 } }));
  await act(async () => { await h.result.current.run() }); expect(h.result.current.data).toBe(1);
  fail = true; await act(async () => { await h.result.current.run() });
  expect(h.result.current.data).toBeUndefined(); expect(h.result.current.error?.message).toBe('bad');
});
