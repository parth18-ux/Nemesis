// Hand-written SVG charts: no chart library, so the look matches the app and the bundle stays small.
import { useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react';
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

export function XYChart({ lines = [], bands = [], points = [], xLabel, yLabel, height = 300, xDomain, yDomain, vline, hline, logX, ariaLabel, tip }: {
  lines?: Line[]; bands?: Band[]; points?: Pt[]; xLabel: string; yLabel: string; height?: number; xDomain?: [number, number]; yDomain?: [number, number];
  vline?: { x: number; label?: string }; hline?: { y: number; label?: string }; logX?: boolean; ariaLabel: string;
  tip?: (x: number) => ReactNode;
}) {
  const [wrap, W] = useWidth();
  const H = height, m = { l: 56, r: 16, t: 14, b: 44 };
  const tx = (v: number) => logX ? Math.log10(v) : v;
  const xs = [...lines.flatMap(l => l.points.map(p => p[0])), ...bands.flatMap(b => b.points.map(p => p[0])), ...points.map(p => p.x)].map(tx);
  const ys = [...lines.flatMap(l => l.points.map(p => p[1])), ...bands.flatMap(b => b.points.flatMap(p => [p[1], p[2]])), ...points.flatMap(p => [p.y, p.lo ?? p.y, p.hi ?? p.y]), ...(hline ? [hline.y] : [])];
  const [x0, x1] = xDomain ? [tx(xDomain[0]), tx(xDomain[1])] : extent(xs, 0.02);
  const [y0, y1] = yDomain ?? extent(ys, 0.08);
  const X = (v: number) => m.l + (tx(v) - x0) / (x1 - x0 || 1) * (W - m.l - m.r);
  const Y = (v: number) => H - m.b - (v - y0) / (y1 - y0 || 1) * (H - m.t - m.b);
  const xt = logX ? logTicks(x0, x1) : ticks(x0, x1, Math.max(3, Math.min(7, Math.floor(W / 100))));
  const path = (pts: [number, number][]) => pts.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('');
  const box = useRef<SVGSVGElement>(null); const [hx, setHx] = useState<number | null>(null);
  const onMove = (e: React.PointerEvent) => {
    if (!tip || !box.current) return; const r = box.current.getBoundingClientRect(); const px = (e.clientX - r.left) / r.width * W;
    if (px < m.l || px > W - m.r) { setHx(null); return }
    const v = x0 + (px - m.l) / (W - m.l - m.r) * (x1 - x0); setHx(logX ? 10 ** v : v);
  };
  return (
    <div className="chart-box" ref={wrap}>
      <svg ref={box} className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel} onPointerMove={onMove} onPointerLeave={() => setHx(null)}>
        <g className="grid">
          {ticks(y0, y1, 5).map(v => <g key={'y' + v}><line x1={m.l} x2={W - m.r} y1={Y(v)} y2={Y(v)} /><text x={m.l - 8} y={Y(v) + 4} textAnchor="end">{sig(v, 3)}</text></g>)}
          {xt.map(v => <g key={'x' + v}><line x1={X(v)} x2={X(v)} y1={m.t} y2={H - m.b} opacity=".5" /><text x={X(v)} y={H - m.b + 16} textAnchor="middle">{sig(v, 3)}</text></g>)}
        </g>
        <text className="axis-label" x={(m.l + W - m.r) / 2} y={H - 6} textAnchor="middle">{xLabel}</text>
        <text className="axis-label" transform={`translate(14 ${(m.t + H - m.b) / 2}) rotate(-90)`} textAnchor="middle">{yLabel}</text>
        {bands.map(b => b.points.length > 1 && <path key={b.id} fill={b.color ?? 'var(--band)'}
          d={path(b.points.map(p => [p[0], p[2]])) + b.points.slice().reverse().map(p => `L${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('') + 'Z'} />)}
        {hline && <g><line x1={m.l} x2={W - m.r} y1={Y(hline.y)} y2={Y(hline.y)} stroke="var(--fg-faint)" strokeDasharray="4 4" />{hline.label && <text x={W - m.r} y={Y(hline.y) - 5} textAnchor="end">{hline.label}</text>}</g>}
        {vline && X(vline.x) >= m.l && X(vline.x) <= W - m.r && <g><line x1={X(vline.x)} x2={X(vline.x)} y1={m.t} y2={H - m.b} stroke="var(--line-strong)" strokeDasharray="3 4" />{vline.label && <text x={X(vline.x) + 5} y={m.t + 10}>{vline.label}</text>}</g>}
        {lines.map(l => <path key={l.id} d={path(l.points)} fill="none" stroke={l.color ?? 'var(--accent)'} strokeWidth={l.width ?? 2.2} strokeDasharray={l.dash} strokeLinejoin="round" />)}
        {points.map((p, i) => (
          <g key={i}>
            {p.lo !== undefined && p.hi !== undefined && <line x1={X(p.x)} x2={X(p.x)} y1={Y(p.lo)} y2={Y(p.hi)} stroke={p.color ?? 'var(--fg)'} strokeWidth={1.5} />}
            <circle cx={X(p.x)} cy={Y(p.y)} r={p.r ?? 5} fill={p.hollow ? 'var(--bg-raised)' : p.color ?? 'var(--fg)'} stroke={p.color ?? 'var(--fg)'} strokeWidth={p.hollow ? 1.5 : 2}><title>{p.label}</title></circle>
          </g>
        ))}
        {hx !== null && <line x1={X(hx)} x2={X(hx)} y1={m.t} y2={H - m.b} stroke="var(--fg-faint)" />}
      </svg>
      {hx !== null && tip && <div className="chart-tip" style={{ left: `${X(hx) / W * 100}%`, top: 8 }}>{tip(hx)}</div>}
    </div>
  );
}

/** Horizontal dot-and-interval rows (model comparison, surface ranking, coverage). */
export function IntervalRows({ rows, xLabel, ariaLabel, refLine, domain }: {
  rows: { label: string; value: number; lo?: number; hi?: number; tone?: string; note?: string }[];
  xLabel: string; ariaLabel: string; refLine?: { x: number; label: string }; domain?: [number, number];
}) {
  const [wrap, W] = useWidth(), narrow = W < 460; // narrow: the label sits above its row
  const rowH = narrow ? 44 : 30, m = { l: narrow ? 8 : 190, r: 70, t: refLine ? 18 : 8, b: 40 }, H = m.t + m.b + rows.length * rowH;
  const [x0, x1] = useMemo(() => domain ?? extent(rows.flatMap(r => [r.value, r.lo ?? r.value, r.hi ?? r.value, ...(refLine ? [refLine.x] : [])]), 0.1), [rows, domain, refLine]);
  const X = (v: number) => m.l + (v - x0) / (x1 - x0 || 1) * (W - m.l - m.r);
  return (
    <div ref={wrap}><svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}>
      <g className="grid">{ticks(x0, x1, Math.max(2, Math.min(6, Math.floor((W - m.l - m.r) / 75)))).map(v => <g key={v}><line x1={X(v)} x2={X(v)} y1={m.t} y2={H - m.b} /><text x={X(v)} y={H - m.b + 16} textAnchor="middle">{sig(v, 3)}</text></g>)}</g>
      <text className="axis-label" x={(m.l + W - m.r) / 2} y={H - 6} textAnchor="middle">{xLabel}</text>
      {refLine && <g><line x1={X(refLine.x)} x2={X(refLine.x)} y1={m.t} y2={H - m.b} stroke="var(--fg-muted)" strokeDasharray="4 3" /><text x={X(refLine.x)} y={11} textAnchor="middle">{refLine.label}</text></g>}
      {rows.map((r, i) => {
        const y = m.t + i * rowH + (narrow ? 32 : rowH / 2), c = r.tone ?? 'var(--accent)';
        return (
          <g key={r.label + i}>
            <text x={narrow ? m.l : m.l - 10} y={narrow ? y - 14 : y + 4} textAnchor={narrow ? 'start' : 'end'} style={{ fill: 'var(--fg-muted)', fontFamily: 'var(--font-sans)', fontSize: 12, stroke: 'var(--bg-raised)', strokeWidth: 4, paintOrder: 'stroke' }}>{r.label}</text>
            {r.lo !== undefined && r.hi !== undefined && <line x1={X(r.lo)} x2={X(r.hi)} y1={y} y2={y} stroke={c} strokeWidth={6} strokeOpacity={.28} strokeLinecap="round" />}
            {r.lo !== undefined && r.hi !== undefined && <line x1={X(r.lo)} x2={X(r.hi)} y1={y} y2={y} stroke={c} strokeWidth={1.5} />}
            <circle cx={X(r.value)} cy={y} r={5} fill={c} stroke="var(--bg-raised)" strokeWidth={2} />
            <text x={W - m.r + 8} y={y + 4} style={{ fill: 'var(--fg)' }}>{r.note ?? r.value.toFixed(3)}</text>
          </g>
        );
      })}
    </svg></div>
  );
}

/** Horizontal bars with an optional target tick (e.g. interval coverage against 90%). */
export function Bars({ rows, max, target, ariaLabel, format = v => sig(v, 3) }: {
  rows: { label: string; value: number; highlight?: boolean; tone?: string }[]; max?: number; target?: number; ariaLabel: string; format?: (v: number) => string;
}) {
  const [wrap, W] = useWidth(), narrow = W < 460;
  const rowH = narrow ? 40 : 26, bar = narrow ? 24 : 6, m = { l: narrow ? 0 : 190, r: 80, t: 4, b: 4 }, H = m.t + m.b + rows.length * rowH;
  const hi = max ?? Math.max(...rows.map(r => r.value), target ?? 0) * 1.05;
  const X = (v: number) => m.l + Math.max(0, Math.min(v / hi, 1)) * (W - m.l - m.r);
  return (
    <div ref={wrap}><svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}>
      {rows.map((r, i) => {
        const y = m.t + i * rowH;
        return (
          <g key={r.label + i}>
            <text x={narrow ? 0 : m.l - 10} y={y + (narrow ? 16 : rowH / 2 + 4)} textAnchor={narrow ? 'start' : 'end'} style={{ fill: r.highlight ? 'var(--fg)' : 'var(--fg-muted)', fontFamily: 'var(--font-sans)', fontSize: 12, fontWeight: r.highlight ? 600 : 400 }}>{r.label}</text>
            <rect x={m.l} y={y + bar} width={W - m.l - m.r} height={14} rx={3} fill="var(--bg-sunken)" />
            <rect x={m.l} y={y + bar} width={X(r.value) - m.l} height={14} rx={3} fill={r.tone ?? (r.highlight ? 'var(--accent)' : 'var(--line-strong)')} />
            <text x={W - m.r + 8} y={y + bar + 11} style={{ fill: 'var(--fg)' }}>{format(r.value)}</text>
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
