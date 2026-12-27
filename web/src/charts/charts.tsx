// Hand-written SVG charts: no chart library, so the look matches the app and the bundle stays small.
import { useEffect, useId, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useGlide } from '../hooks/useMotion';
import { sig } from '../utils/format';

export function ticks(lo: number, hi: number, n = 5): number[] {
  if (!(hi > lo)) return [lo];
  const step0 = (hi - lo) / n, mag = 10 ** Math.floor(Math.log10(step0)), r = step0 / mag;
  const step = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * mag;
  const out: number[] = []; for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-9; v += step) out.push(+v.toPrecision(12));
  return out;
}

/** Decade ticks at 1, 2 and 5 for a log axis given in log10 units. */
export function logTicks(lo: number, hi: number): number[] {
  const out: number[] = [];
  for (let e = Math.floor(lo); e <= Math.ceil(hi); e++) for (const k of [1, 2, 5]) { const l = e + Math.log10(k); if (l >= lo - 1e-9 && l <= hi + 1e-9) out.push(+(k * 10 ** e).toPrecision(12)) }
  return out.length > 9 ? out.filter(v => Number.isInteger(+Math.log10(v).toFixed(9))) : out;
}

/** Draw at the real pixel width, so chart text keeps its size in narrow panels and on phones. */
function useWidth() {
  const ref = useRef<HTMLDivElement>(null); const [w, setW] = useState(760);
  useLayoutEffect(() => {
    const el = ref.current; if (!el || typeof ResizeObserver === 'undefined') return;
    const ro = new ResizeObserver(([e]) => { if (e.contentRect.width > 0) setW(Math.max(260, Math.round(e.contentRect.width))) });
    ro.observe(el); return () => ro.disconnect();
  }, []);
  return [ref, w] as const;
}

export function extent(vals: number[], pad = 0.05): [number, number] {
  const f = vals.filter(Number.isFinite); if (!f.length) return [0, 1];
  let lo = Math.min(...f), hi = Math.max(...f); if (lo === hi) { lo -= 0.5; hi += 0.5 }
  const p = (hi - lo) * pad; return [lo - p, hi + p];
}

export interface Line { id: string; points: [number, number][]; color?: string; dash?: string; width?: number; label?: string }
export interface Band { id: string; points: [number, number, number][]; color?: string } // x, lo, hi
export interface Pt { x: number; y: number; lo?: number; hi?: number; color?: string; r?: number; label?: string; hollow?: boolean }

type View = [number, number, number, number]; // x0, x1, y0, y1 in axis units (log10 for a log axis)
const BATCH = 400; // above this many points they are drawn as one path per colour

/** Lines, bands and points on two axes. New data of the same shape glides into place; the plot zooms with the buttons,
 *  a double click, Ctrl + wheel or a pinch, and pans by dragging once zoomed. */
export function XYChart({ lines = [], bands = [], points = [], xLabel, yLabel, height = 300, xDomain, yDomain, vline, hline, logX, ariaLabel, tip }: {
  lines?: Line[]; bands?: Band[]; points?: Pt[]; xLabel: string; yLabel: string; height?: number; xDomain?: [number, number]; yDomain?: [number, number];
  vline?: { x: number; label?: string }; hline?: { y: number; label?: string }; logX?: boolean; ariaLabel: string;
  tip?: (x: number) => ReactNode;
}) {
  const [wrap, W] = useWidth(), clip = useId();
  const H = height, m = { l: 56, r: 16, t: 14, b: 46 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
  const tx = (v: number) => logX ? Math.log10(v) : v, untx = (v: number) => logX ? 10 ** v : v;
  const xs = [...lines.flatMap(l => l.points.map(p => p[0])), ...bands.flatMap(b => b.points.map(p => p[0])), ...points.map(p => p.x)].map(tx);
  const ys = [...lines.flatMap(l => l.points.map(p => p[1])), ...bands.flatMap(b => b.points.flatMap(p => [p[1], p[2]])), ...points.flatMap(p => [p.y, p.lo ?? p.y, p.hi ?? p.y]), ...(hline ? [hline.y] : [])];
  const home = [...(xDomain ? xDomain.map(tx) : extent(xs, 0.02)), ...(yDomain ?? extent(ys, 0.08))] as View, homeKey = home.join();
  const [view, setView] = useState<View | null>(null); const [drag, setDrag] = useState(false);
  useEffect(() => setView(null), [homeKey]);

  // everything that moves, as one list of numbers, so axes and marks glide together
  const g = useGlide([...(view ?? home),
    ...lines.flatMap(l => l.points.flatMap(p => [tx(p[0]), p[1]])), ...bands.flatMap(b => b.points.flatMap(p => [tx(p[0]), p[1], p[2]])),
    ...points.flatMap(p => [tx(p.x), p.y, p.lo ?? NaN, p.hi ?? NaN]), vline ? tx(vline.x) : NaN, hline ? hline.y : NaN], drag ? 1 : 450);
  let at = 4; const take = (n: number, w: number) => Array.from({ length: n }, () => { const v = g.slice(at, at + w); at += w; return v });
  const [x0, x1, y0, y1] = g, gl = lines.map(l => take(l.points.length, 2)), gb = bands.map(b => take(b.points.length, 3)), gp = take(points.length, 4), [vx, hy] = g.slice(at);
  const X = (v: number) => m.l + (v - x0) / (x1 - x0 || 1) * pw, Y = (v: number) => H - m.b - (v - y0) / (y1 - y0 || 1) * ph;
  const xt = logX ? logTicks(x0, x1) : ticks(x0, x1, Math.max(3, Math.min(7, Math.floor(W / 100))));
  const path = (pts: number[][]) => pts.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('');

  const box = useRef<SVGSVGElement>(null), touch = useRef(new Map<number, [number, number]>()); const [hover, setHover] = useState<[number, number] | null>(null);
  const local = (e: { clientX: number; clientY: number }): [number, number] => { const r = box.current!.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * W, (e.clientY - r.top) / r.height * H] };
  const zoom = (k: number, px = m.l + pw / 2, py = m.t + ph / 2) => setView(v => {
    const [a, b, c, d] = v ?? home, cx = a + (px - m.l) / pw * (b - a), cy = d - (py - m.t) / ph * (d - c);
    const n = [cx - (cx - a) * k, cx + (b - cx) * k, cy - (cy - c) * k, cy + (d - cy) * k] as View;
    return n[1] - n[0] >= (home[1] - home[0]) * .999 ? null : n[1] - n[0] < (home[1] - home[0]) / 60 ? v : n; // out: the whole plot; in: 60 times at most
  });
  const zoomRef = useRef(zoom); zoomRef.current = zoom;
  useEffect(() => { // React attaches wheel handlers as passive, which cannot stop the page from zooming
    const el = box.current; if (!el) return;
    const f = (e: WheelEvent) => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); const r = el.getBoundingClientRect(), s = el.viewBox.baseVal.width / r.width; zoomRef.current(e.deltaY > 0 ? 1.2 : 1 / 1.2, (e.clientX - r.left) * s, (e.clientY - r.top) * s) };
    el.addEventListener('wheel', f, { passive: false }); return () => el.removeEventListener('wheel', f);
  }, []);
  const onMove = (e: React.PointerEvent) => {
    const p = local(e), was = touch.current.get(e.pointerId);
    if (view && was) {
      const other = [...touch.current].find(([id]) => id !== e.pointerId)?.[1];
      if (other) zoom(Math.hypot(was[0] - other[0], was[1] - other[1]) / Math.max(1, Math.hypot(p[0] - other[0], p[1] - other[1])), (p[0] + other[0]) / 2, (p[1] + other[1]) / 2);
      else { const dx = (was[0] - p[0]) / pw, dy = (p[1] - was[1]) / ph; setView(v => { const [a, b, c, d] = v ?? home; return [a + dx * (b - a), b + dx * (b - a), c + dy * (d - c), d + dy * (d - c)] }) }
      touch.current.set(e.pointerId, p); setHover(null); return;
    }
    setHover(p[0] < m.l || p[0] > W - m.r || p[1] < m.t || p[1] > H - m.b ? null : p);
  };
  const down = (e: React.PointerEvent) => { if (!view) { onMove(e); return } (e.target as Element).setPointerCapture?.(e.pointerId); touch.current.set(e.pointerId, local(e)); setDrag(true) };
  const up = (e: React.PointerEvent) => { touch.current.delete(e.pointerId); if (!touch.current.size) setDrag(false) };

  // what is under the pointer: the caller's text for this x, else the nearest point, else the lines at this x
  let mark: [number, number | null, ReactNode] | null = null;
  if (hover) {
    const hx = untx(x0 + (hover[0] - m.l) / pw * (x1 - x0));
    if (tip) mark = [hover[0], null, tip(hx)];
    else {
      let best = -1, d = 28; gp.forEach((p, i) => { const q = Math.hypot(X(p[0]) - hover[0], Y(p[1]) - hover[1]); if (q < d) { d = q; best = i } });
      if (best >= 0) { const p = points[best]; mark = [X(gp[best][0]), Y(gp[best][1]), <>{p.label && <>{p.label}<br /></>}{xLabel.split(' (')[0]} {sig(p.x, 4)}<br />{yLabel.split(' (')[0]} {sig(p.y, 4)}</>] }
      else if (lines.some(l => l.points.length > 2)) {
        const near = lines.filter(l => l.points.length > 2).map(l => ({ l, q: l.points.reduce((a, b) => Math.abs(tx(b[0]) - tx(hx)) < Math.abs(tx(a[0]) - tx(hx)) ? b : a) }));
        mark = [X(tx(near[0].q[0])), null, <>{sig(near[0].q[0], 4)}{near.map(({ l, q }) => <span key={l.id} style={{ display: 'block', color: l.color ?? 'var(--accent)' }}>{l.label ? `${l.label} ` : ''}{sig(q[1], 4)}</span>)}</>];
      }
    }
  }
  const many = points.length > BATCH, colours = many ? [...new Set(points.map(p => p.color ?? 'var(--fg)'))] : [];
  return (
    <div className="chart-box" ref={wrap}>
      <div className="chart-tools">
        {view && <button type="button" className="txt" onClick={() => setView(null)}>Reset view</button>}
        <button type="button" aria-label="Zoom out" disabled={!view} onClick={() => zoom(1.6)}>−</button><button type="button" aria-label="Zoom in" onClick={() => zoom(1 / 1.6)}>+</button>
      </div>
      <svg ref={box} className={`chart${view ? ' zoomed' : ''}`} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}
        onPointerMove={onMove} onPointerDown={down} onPointerUp={up} onPointerCancel={up} onPointerLeave={() => setHover(null)} onDoubleClick={e => zoom(1 / 1.8, ...local(e))}>
        <clipPath id={clip}><rect x={m.l} y={m.t} width={pw} height={ph} /></clipPath>
        <g className="grid">
          {ticks(y0, y1, 5).map(v => <g key={'y' + v}><line x1={m.l} x2={W - m.r} y1={Y(v)} y2={Y(v)} /><text x={m.l - 8} y={Y(v) + 4} textAnchor="end">{sig(v, 3)}</text></g>)}
          {xt.map(v => <g key={'x' + v}><line x1={X(tx(v))} x2={X(tx(v))} y1={m.t} y2={H - m.b} opacity=".5" /><text x={X(tx(v))} y={H - m.b + 17} textAnchor="middle">{sig(v, 3)}</text></g>)}
        </g>
        <text className="axis-label" x={m.l + pw / 2} y={H - 6} textAnchor="middle">{xLabel}</text>
        <text className="axis-label" transform={`translate(14 ${m.t + ph / 2}) rotate(-90)`} textAnchor="middle">{yLabel}</text>
        <g clipPath={view ? `url(#${clip})` : undefined}><g className="plot">
          {gb.map((b, i) => b.length > 1 && <path key={bands[i].id} fill={bands[i].color ?? 'var(--band)'}
            d={path(b.map(p => [p[0], p[2]])) + b.slice().reverse().map(p => `L${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('') + 'Z'} />)}
          {hline && <g><line x1={m.l} x2={W - m.r} y1={Y(hy)} y2={Y(hy)} stroke="var(--fg-faint)" strokeDasharray="4 4" />{hline.label && <text x={W - m.r} y={Y(hy) - 5} textAnchor="end">{hline.label}</text>}</g>}
          {vline && X(vx) >= m.l && X(vx) <= W - m.r && <g><line x1={X(vx)} x2={X(vx)} y1={m.t} y2={H - m.b} stroke="var(--line-strong)" strokeDasharray="3 4" />{vline.label && <text x={X(vx) + (X(vx) > W - 90 ? -5 : 5)} y={m.t + 10} textAnchor={X(vx) > W - 90 ? 'end' : 'start'}>{vline.label}</text>}</g>}
          {gl.map((l, i) => <path key={lines[i].id} d={path(l)} fill="none" stroke={lines[i].color ?? 'var(--accent)'} strokeWidth={lines[i].width ?? 2.4} strokeDasharray={lines[i].dash} strokeLinejoin="round" strokeLinecap={lines[i].dash ? undefined : 'round'} />)}
          {many ? colours.map(c => <path key={c} d={gp.filter((_, i) => (points[i].color ?? 'var(--fg)') === c).map(p => `M${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}h0`).join('')} stroke={c} strokeWidth={view ? 7 : 5} strokeLinecap="round" strokeOpacity={.7} />)
            : points.map((p, i) => { const [px, py, lo, hi] = gp[i]; return (
              <g key={i}>
                {p.lo !== undefined && p.hi !== undefined && <line x1={X(px)} x2={X(px)} y1={Y(lo)} y2={Y(hi)} stroke={p.color ?? 'var(--fg)'} strokeWidth={1.5} />}
                <circle cx={X(px)} cy={Y(py)} r={p.r ?? 5} fill={p.hollow ? 'var(--bg-raised)' : p.color ?? 'var(--fg)'} stroke={p.color ?? 'var(--fg)'} strokeWidth={p.hollow ? 1.5 : 2} />
              </g>) })}
        </g></g>
        {mark && <><line x1={mark[0]} x2={mark[0]} y1={m.t} y2={H - m.b} stroke="var(--fg-faint)" />{mark[1] !== null && <circle cx={mark[0]} cy={mark[1]} r={8} fill="none" stroke="var(--fg)" strokeWidth={1.5} />}</>}
      </svg>
      {mark && <div className="chart-tip" style={{ left: `${mark[0] / W * 100}%`, top: 40, transform: `translateX(${mark[0] > W * .6 ? 'calc(-100% - 12px)' : '12px'})` }}>{mark[2]}</div>}
    </div>
  );
}

/** A drop before impact and at its widest, both drawn to the scale of the predicted ratio. The flattened height
 *  follows from keeping the volume; the outline itself is schematic. Whiskers show the 90% interval. */
export function DropScale({ beta, lo, hi, D_mm, height = 132, tone = 'var(--accent)' }: { beta: number; lo?: number; hi?: number; D_mm?: number; height?: number; tone?: string }) {
  const [b, l, u] = useGlide([beta, lo ?? beta, hi ?? beta], 800, 1);
  const W = 420, H = height, base = H - 34, d = Math.min(W / Math.max(5.2, (hi ?? beta) + 1.7), H - 62), x0 = d / 2 + 6, cx = d + 26 + (W - d - 26) / 2, w = b * d, h = Math.max(4, d / (b * b) * 1.5);
  const flat = `M${cx - w / 2},${base}C${cx - w / 2 - 2},${base - h * 1.5} ${cx - w / 4},${base - h * .9} ${cx},${base - h * .9}S${cx + w / 2 + 2},${base - h * 1.5} ${cx + w / 2},${base}Z`;
  return (
    <svg className="drop-scale" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Drop to scale: the widest spread is ${beta.toFixed(2)} times the drop diameter`}>
      <circle cx={x0} cy={base - d / 2} r={d / 2} fill="none" stroke="var(--fg-muted)" strokeDasharray="3 3" />
      <line x1={0} x2={W} y1={base + 1} y2={base + 1} stroke="var(--line-strong)" strokeWidth={2} />
      <path d={flat} fill={tone} fillOpacity={.28} stroke={tone} strokeWidth={1.8} />
      {lo !== undefined && [l, u].map((v, i) => [-1, 1].map(s => <line key={`${i}${s}`} x1={cx + s * v * d / 2} x2={cx + s * v * d / 2} y1={base - 14} y2={base + 7} stroke={tone} strokeDasharray="2 2" />))}
      <text x={x0} y={H - 12} textAnchor="middle">D₀{D_mm ? ` ${sig(D_mm, 3)} mm` : ''}</text>
      <text x={cx} y={H - 12} textAnchor="middle">Dmax{D_mm ? ` ${sig(D_mm * beta, 3)} mm` : ` = ${beta.toFixed(2)} D₀`}</text>
    </svg>
  );
}

/** Room for the longest label, so short names do not push the marks to the right. */
const labelRoom = (rows: { label: string }[]) => Math.min(190, Math.max(...rows.map(r => r.label.length), 0) * 6.9 + 18);

/** Horizontal dot-and-interval rows (model comparison, surface ranking, coverage). */
export function IntervalRows({ rows, xLabel, ariaLabel, refLine, domain }: {
  rows: { label: string; value: number; lo?: number; hi?: number; tone?: string; note?: string }[];
  xLabel: string; ariaLabel: string; refLine?: { x: number; label: string }; domain?: [number, number];
}) {
  const [wrap, W] = useWidth(), narrow = W < 460; // narrow: the label sits above its row
  const rowH = narrow ? 44 : 30, m = { l: narrow ? 8 : labelRoom(rows), r: 70, t: refLine ? 18 : 8, b: 40 }, H = m.t + m.b + rows.length * rowH;
  const [x0, x1] = useMemo(() => domain ?? extent(rows.flatMap(r => [r.value, r.lo ?? r.value, r.hi ?? r.value, ...(refLine ? [refLine.x] : [])]), 0.1), [rows, domain, refLine]);
  const g = useGlide(rows.flatMap(r => [r.value, r.lo ?? r.value, r.hi ?? r.value]), 600);
  const X = (v: number) => m.l + (v - x0) / (x1 - x0 || 1) * (W - m.l - m.r);
  return (
    <div ref={wrap}><svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}>
      <g className="grid">{ticks(x0, x1, Math.max(2, Math.min(6, Math.floor((W - m.l - m.r) / 75)))).map(v => <g key={v}><line x1={X(v)} x2={X(v)} y1={m.t} y2={H - m.b} /><text x={X(v)} y={H - m.b + 16} textAnchor="middle">{sig(v, 3)}</text></g>)}</g>
      <text className="axis-label" x={(m.l + W - m.r) / 2} y={H - 6} textAnchor="middle">{xLabel}</text>
      {refLine && <g><line x1={X(refLine.x)} x2={X(refLine.x)} y1={m.t} y2={H - m.b} stroke="var(--fg-muted)" strokeDasharray="4 3" /><text x={X(refLine.x)} y={11} textAnchor="middle">{refLine.label}</text></g>}
      {rows.map((r, i) => {
        const y = m.t + i * rowH + (narrow ? 32 : rowH / 2), c = r.tone ?? 'var(--accent)', [val, lo, hi] = g.slice(3 * i);
        return (
          <g key={r.label + i}>
            <text x={narrow ? m.l : m.l - 10} y={narrow ? y - 14 : y + 4} textAnchor={narrow ? 'start' : 'end'} style={{ fill: 'var(--fg-muted)', fontFamily: 'var(--font-sans)', fontSize: 12, stroke: 'var(--bg-raised)', strokeWidth: 4, paintOrder: 'stroke' }}>{r.label}</text>
            {r.lo !== undefined && r.hi !== undefined && <rect x={X(lo)} width={Math.max(0, X(hi) - X(lo))} y={y - 5} height={10} fill={c} fillOpacity={.24} />}
            {r.lo !== undefined && r.hi !== undefined && <line x1={X(lo)} x2={X(hi)} y1={y} y2={y} stroke={c} strokeWidth={1.5} />}
            <circle cx={X(val)} cy={y} r={5} fill={c} stroke="var(--bg-raised)" strokeWidth={2} />
            <text x={W - m.r + 8} y={y + 4} style={{ fill: 'var(--fg)' }}>{r.note ?? r.value.toFixed(3)}</text>
          </g>
        );
      })}
    </svg></div>
  );
}

/** Horizontal bars with an optional target tick (e.g. interval coverage against 90%). */
export function Bars({ rows, max, target, ariaLabel, format = v => sig(v, 3) }: {
  rows: { label: string; value: number; highlight?: boolean; tone?: string; text?: string }[]; max?: number; target?: number; ariaLabel: string; format?: (v: number) => string;
}) {
  const [wrap, W] = useWidth(), narrow = W < 460;
  const rowH = narrow ? 40 : 26, bar = narrow ? 24 : 6, m = { l: narrow ? 0 : labelRoom(rows), r: 80, t: 4, b: 4 }, H = m.t + m.b + rows.length * rowH;
  const hi = max ?? Math.max(...rows.map(r => r.value), target ?? 0) * 1.05;
  const g = useGlide(rows.map(r => r.value), 900, 0);
  const X = (v: number) => m.l + Math.max(0, Math.min(v / hi, 1)) * (W - m.l - m.r);
  return (
    <div ref={wrap}><svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}>
      {rows.map((r, i) => {
        const y = m.t + i * rowH;
        return (
          <g key={r.label + i}>
            <text x={narrow ? 0 : m.l - 10} y={y + (narrow ? 16 : rowH / 2 + 4)} textAnchor={narrow ? 'start' : 'end'} style={{ fill: r.highlight ? 'var(--fg)' : 'var(--fg-muted)', fontFamily: 'var(--font-sans)', fontSize: 12, fontWeight: r.highlight ? 600 : 400 }}>{r.label}</text>
            <rect x={m.l} y={y + bar} width={W - m.l - m.r} height={12} fill="var(--line)" />
            <rect x={m.l} y={y + bar} width={X(g[i]) - m.l} height={12} fill={r.tone ?? (r.highlight ? 'var(--accent)' : 'var(--fg-faint)')} />
            <text x={W - m.r + 8} y={y + bar + 11} style={{ fill: 'var(--fg)' }}>{r.text ?? format(r.value)}</text>
          </g>
        );
      })}
      {target !== undefined && <line x1={X(target)} x2={X(target)} y1={0} y2={H} stroke="var(--fg)" strokeWidth={1.5} strokeDasharray="2 3" />}
    </svg></div>
  );
}

/** Measured against predicted with the identity line (data explorer, held-out predictions). */
export function Parity({ pts, ariaLabel, xLabel, yLabel }: { pts: { x: number; y: number; color?: string }[]; ariaLabel: string; xLabel: string; yLabel: string }) {
  const [lo, hi] = extent(pts.flatMap(p => [p.x, p.y]), 0.04);
  return <XYChart ariaLabel={ariaLabel} xLabel={xLabel} yLabel={yLabel} xDomain={[lo, hi]} yDomain={[lo, hi]} height={340}
    lines={[{ id: 'id', points: [[lo, lo], [hi, hi]], color: 'var(--fg-faint)', dash: '4 4', width: 1.2 }]}
    points={pts.map(p => ({ x: p.x, y: p.y, r: 2.6, color: p.color ?? 'var(--accent)' }))} />;
}

export function Legend({ items }: { items: { label: string; color: string; dash?: boolean }[] }) {
  return <div className="legend">{items.map(i => <span key={i.label}><i style={{ background: i.color, ...(i.dash ? { backgroundImage: `repeating-linear-gradient(90deg, ${i.color} 0 4px, transparent 4px 7px)`, background: 'none' } : {}) }} />{i.label}</span>)}</div>;
}
