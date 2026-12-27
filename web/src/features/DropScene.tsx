import { useEffect, useRef, useState } from 'react';
import { Icon } from '../components/Icon';
import { Slider } from '../components/ui';
import { reducedMotion } from '../hooks/useMotion';
import { fmt, sig } from '../utils/format';

export type Phase = 'approach' | 'impact' | 'spreading' | 'maximum' | 'recoil' | 'rebound';
/** Where each phase starts on the drawing's own clock (0 to 1). The clock is not physical time. */
export const PHASES: { k: Phase; at: number; label: string; text: string }[] = [
  { k: 'approach', at: 0, label: 'Approach', text: 'The drop falls as a near sphere. The Weber number compares its kinetic energy with surface tension, and the Reynolds number compares inertia with viscosity.' },
  { k: 'impact', at: .24, label: 'Impact', text: 'The base flattens and the pressure under the drop turns downward motion into outward motion. If air stays in the laser tracks, the liquid touches only the plateaus, whose share of the area is φ.' },
  { k: 'spreading', at: .3, label: 'Spreading', text: 'A thin sheet with a thicker rim runs outward. Viscosity dissipates part of the energy and the growing surface stores the rest.' },
  { k: 'maximum', at: .52, label: 'Maximum spread', text: 'The sheet stops at its widest. Dmax divided by D₀ is βmax, the quantity the models predict. This is the only frame drawn from a model result.' },
  { k: 'recoil', at: .62, label: 'Recoil', text: 'Surface tension pulls the liquid back towards the centre. No deployed model predicts this motion.' },
  { k: 'rebound', at: .82, label: 'Rebound', text: 'On these surfaces every measured drop left the plate again. Contact time and rebound efficiency below are measurements, not predictions.' },
];
export const phaseAt = (t: number) => PHASES.reduce((a, p) => t >= p.at ? p : a, PHASES[0]);

const ease = (u: number) => u * u * (3 - 2 * u), unit = (v: number, a: number, b: number) => Math.max(0, Math.min(1, (v - a) / (b - a)));
/** Width (in drop diameters) and height of the drop's base above the plate at clock t. Only width at `maximum` is physical. */
export function pose(t: number, beta: number): { w: number; lift: number } {
  if (t < .24) return { w: 1, lift: 1.7 * (1 - (t / .24) ** 1.35) };
  if (t < .52) return { w: 1 + (beta - 1) * Math.sin(unit(t, .24, .52) * Math.PI / 2), lift: 0 };
  if (t < .62) return { w: beta, lift: 0 };
  if (t < .82) return { w: beta + (.8 - beta) * ease(unit(t, .62, .82)), lift: 0 };
  const u = unit(t, .82, 1); return { w: 1 - .2 * Math.cos(u * 3 * Math.PI) * (1 - u), lift: 1.25 * Math.sin(u * Math.PI / 2) };
}

/** Outline of a drop w diameters wide that keeps its volume (an ellipsoid, thinned in the middle when it is wide). */
function outline(cx: number, base: number, R: number, w: number) {
  const a = w * R, c = R / (w * w), k = Math.max(0, Math.min(1, (w - 1.25) / .9)); let d = '';
  for (let i = 0; i <= 80; i++) {
    const q = i / 80 * 2 * Math.PI, s = Math.sin(q), co = Math.cos(q), y = c + c * s * (s > 0 ? 1 + k * (1.7 * co * co - .55) : 1);
    d += `${i ? 'L' : 'M'}${(cx + a * co).toFixed(1)},${(base - y).toFixed(1)}`;
  }
  return d + 'Z';
}

export interface Texture { spacing: number; depth: number; phi: number }

export function DropScene({ V, D_mm, beta, lo, hi, surface, texture, bounce, run }: {
  V: number; D_mm: number; beta?: number; lo?: number; hi?: number; surface: string; texture?: Texture; bounce: boolean; run: number;
}) {
  const [t, setT] = useState(() => reducedMotion() ? .52 : 0), [play, setPlay] = useState(false), end = bounce ? 1 : .6;
  const clock = useRef(t); clock.current = t;
  const replay = () => { if (reducedMotion()) { setT(.55); return } setT(0); clock.current = 0; setPlay(true) };
  useEffect(() => { if (run) replay() }, [run]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!play) return; let id = 0, last = performance.now();
    const step = () => {
      const n = performance.now(), slow = clock.current > .24 && clock.current < .62 ? .09 : .2; // slower while it spreads
      clock.current = Math.min(end, clock.current + (n - last) / 1000 * slow); last = n; setT(clock.current);
      if (clock.current >= end) setPlay(false); else id = requestAnimationFrame(step);
    };
    id = requestAnimationFrame(step); return () => cancelAnimationFrame(id);
  }, [play, end]);

  const W = 760, H = 400, base = 318, cx = W / 2, b = beta ?? 1.9, R = Math.min(52, (W - 120) / 2 / Math.max(hi ?? b, 2)), now = phaseAt(Math.min(t, end)), p = pose(Math.min(t, end), b), y = base - p.lift * 2 * R;
  const gap = texture ? 9 + 26 * Math.log2(Math.max(1, texture.spacing / 25)) / 5 : 0, deep = texture ? Math.min(26, 4 + texture.depth * .8) : 0, flat = texture ? gap * Math.sqrt(Math.max(.02, Math.min(.98, texture.phi))) : 0;
  let plate = `M0,${H}V${base}`; if (texture) for (let x = 0; x < W; x += gap) plate += `H${x.toFixed(1)}v${deep}h${(gap - flat).toFixed(1)}v${-deep}`; plate += `H${W}V${H}Z`;
  const widest = now.k === 'maximum' && beta !== undefined;
  return (
    <div className="scene">
      <div className="scene-view">
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Schematic drop on ${surface}, phase ${now.label.toLowerCase()}`}>
          <defs><radialGradient id="dropfill" cx=".38" cy=".25" r=".9"><stop offset="0" stopColor="#d9f1ff" stopOpacity=".95" /><stop offset=".35" stopColor="#8fd3ff" stopOpacity=".78" /><stop offset="1" stopColor="#1f6fc4" stopOpacity=".72" /></radialGradient>
            <linearGradient id="plate" x2="0" y2="1"><stop offset="0" stopColor="#464b57" /><stop offset="1" stopColor="#12151c" /></linearGradient></defs>
          <path d={plate} fill="url(#plate)" stroke="#6e7584" strokeWidth=".8" />
          {t < .24 && <g className="v-arrow"><line x1={cx + R + 26} x2={cx + R + 26} y1={y - 2 * R} y2={y - 8} /><path d={`M${cx + R + 20},${y - 14}l6,8l6,-8`} /><text x={cx + R + 38} y={y - R}>V {sig(V, 3)} m/s</text></g>}
          <ellipse cx={cx} cy={base + 2} rx={R * p.w * .95} ry={5} fill="#000" opacity={.5 / (1 + p.lift * 2)} />
          <path d={outline(cx, y, R, p.w)} fill="url(#dropfill)" stroke="#d9f1ff" strokeWidth="1.2" />
          {(now.k === 'approach' || now.k === 'impact') && <g className="dim"><line x1={cx - R} x2={cx + R} y1={y - 2 * R - 14} y2={y - 2 * R - 14} /><text x={cx} y={y - 2 * R - 22} textAnchor="middle">D₀ {sig(D_mm, 3)} mm</text></g>}
          {widest && <g className="dim">
            <line x1={cx - R * b} x2={cx + R * b} y1={base - 74} y2={base - 74} />{[-1, 1].map(s => <line key={s} x1={cx + s * R * b} x2={cx + s * R * b} y1={base - 82} y2={base - 6} />)}
            {lo !== undefined && hi !== undefined && [-1, 1].map(s => <rect key={s} x={s < 0 ? cx - R * hi : cx + R * lo} width={R * (hi - lo)} y={base - 82} height={76} fill="#2f9dff" opacity=".3" stroke="none" />)}
            <text x={cx} y={base - 86} textAnchor="middle">Dmax {fmt(beta * D_mm, 2)} mm = {fmt(beta, 3)} D₀</text></g>}
          <text className="cap" x={14} y={H - 14}>{surface}{texture ? ` · tracks ${sig(texture.spacing, 3)} µm apart, ${sig(texture.depth, 3)} µm deep, drawn enlarged` : ' · smooth'}</text>
        </svg>
        <div className="scene-tag"><span className="badge b-sim">Schematic motion</span>{widest && <span className="badge b-info">Width from the model</span>}</div>
      </div>
      <div className="phases" role="group" aria-label="Impact phase">{PHASES.map((x, i) => { const off = x.at >= .62 && !bounce; return (
        <button key={x.k} type="button" aria-pressed={now.k === x.k} disabled={off} title={off ? 'No measurement for this surface and fluid' : undefined} onClick={() => { setPlay(false); setT(Math.min(end, x.at + (x.k === 'maximum' ? .04 : x.k === 'approach' ? .06 : .035))) }}><span className="mono">{i + 1}</span>{x.label}</button>) })}</div>
      <div className="scene-ctl">
        <button type="button" className="btn sm" onClick={() => play ? setPlay(false) : t >= end ? replay() : setPlay(true)}><Icon name={play ? 'pause' : 'play'} size={13} />{play ? 'Pause' : 'Play'}</button>
        <Slider label="Position in the animation" min={0} max={100} value={Math.round(Math.min(t, end) * 100)} onChange={v => { setPlay(false); setT(Math.min(end, v / 100)) }} />
      </div>
      <p className="scene-text" aria-live={play ? 'off' : 'polite'}><strong>{now.label}.</strong> {now.text}</p>
    </div>
  );
}
