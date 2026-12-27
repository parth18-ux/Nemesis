import { useEffect, useRef, useState } from 'react';

export const reducedMotion = () => typeof matchMedia !== 'function' || matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Glides from the numbers on screen to new ones of the same length. Anything else (first data, another shape,
 *  a large set, reduced motion) is shown at once. Only the drawing is in between: labels and exports use the real values. */
export function useGlide(target: number[], ms = 450, from?: number): number[] {
  const [now, set] = useState<number[]>(() => from === undefined || reducedMotion() ? target : target.map(() => from));
  const shown = useRef(now); shown.current = now;
  const key = target.join();
  const same = now.length === target.length && target.length <= 2000;
  useEffect(() => {
    const a = shown.current;
    if (a.length !== target.length || target.length > 2000 || reducedMotion()) { set(target); return }
    if (a.every((v, i) => Object.is(v, target[i]))) return;
    let id = 0; const t0 = performance.now();
    const step = () => {
      const p = Math.min(1, Math.max(0, (performance.now() - t0) / ms)), e = 1 - (1 - p) ** 3;
      set(p === 1 ? target : target.map((v, i) => Number.isFinite(a[i]) && Number.isFinite(v) ? a[i] + (v - a[i]) * e : v));
      if (p < 1) id = requestAnimationFrame(step);
    };
    id = requestAnimationFrame(step); return () => cancelAnimationFrame(id);
  }, [key, ms]); // eslint-disable-line react-hooks/exhaustive-deps
  return same ? now : target;
}
