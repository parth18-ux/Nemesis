import { useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router';
import { LABS, NAV } from '../app/nav';
import type { ApiError } from '../api/client';
import { check, type Limit } from '../features/fluids';
import type { EvidenceLevel } from '../features/fluids';
import { useGlide } from '../hooks/useMotion';
import { fmt } from '../utils/format';
import { Icon } from './Icon';

/** A number that counts to its value. The moving digits are decoration; the real value is in the page from the start. */
export function Num({ v, d = 3, f, testid }: { v: number; d?: number; f?: (x: number) => string; testid?: string }) {
  const [x] = useGlide([v], 700, 0), show = f ?? ((n: number) => fmt(n, d));
  return <><span aria-hidden="true">{show(x)}</span><span className="sr-only" data-testid={testid}>{show(v)}</span></>;
}

/** Page title over a micrograph of one of the measured surfaces (chosen per page in nav.ts). */
export function PageHead({ eyebrow, title, children, actions }: { eyebrow?: string; title: string; children?: ReactNode; actions?: ReactNode }) {
  const { pathname } = useLocation(), sem = NAV.flatMap(g => g.items).find(i => i.to === pathname)?.sem ?? 'D200_43';
  return (
    <header className="page-head bleed" data-theme="dark" style={{ color: 'var(--fg)' }}>
      <div className="media"><img src={`/sem/${sem}.jpg`} alt="" /></div>
      <div className="inner">
        <div>{eyebrow && <div className="eyebrow">{eyebrow}</div>}<h1>{title}</h1></div>
        <div>{children && <p>{children}</p>}{actions && <div className="row">{actions}</div>}</div>
      </div>
      {LABS.some(l => l.to === pathname) && <nav className="labs" aria-label="Laboratories">{LABS.map((l, i) => <Link key={l.to} to={l.to} aria-current={l.to === pathname ? 'page' : undefined}><span className="mono">{i + 1}</span>{l.label}</Link>)}</nav>}
    </header>
  );
}

export function Panel({ title, sub, actions, children, flush, className = '', id }: {
  title?: ReactNode; sub?: ReactNode; actions?: ReactNode; children: ReactNode; flush?: boolean; className?: string; id?: string;
}) {
  return (
    <section className={`panel ${className}`} id={id} aria-label={typeof title === 'string' ? title : undefined}>
      {(title || actions) && <div className="panel-h"><div>{title && <h2>{title}</h2>}{sub && <div className="sub">{sub}</div>}</div>{actions && <div className="row">{actions}</div>}</div>}
      <div className={`panel-b${flush ? ' flush' : ''}`}>{children}</div>
    </section>
  );
}

export function Stat({ k, v, unit, s }: { k: ReactNode; v: ReactNode; unit?: string; s?: ReactNode }) {
  return <div className="stat"><div className="k">{k}</div><div className="v">{v}{unit && <small>{unit}</small>}</div>{s && <div className="s">{s}</div>}</div>;
}

type Tone = 'ok' | 'warn' | 'bad' | 'info' | 'sim' | 'muted' | 'accent';
export function Badge({ tone = 'muted', children, plain, title }: { tone?: Tone; children: ReactNode; plain?: boolean; title?: string }) {
  return <span className={`badge b-${tone}${plain ? ' plain' : ''}`} title={title}>{children}</span>;
}

const EVIDENCE: Record<EvidenceLevel, { tone: Tone; text: string }> = {
  validated: { tone: 'ok', text: 'Validated in domain' }, preliminary: { tone: 'info', text: 'Preliminary' },
  experimental: { tone: 'warn', text: 'Experimental' }, simulation: { tone: 'sim', text: 'Simulation only' },
  unavailable: { tone: 'muted', text: 'Unavailable' },
};
export function EvidenceBadge({ level }: { level: EvidenceLevel }) { const e = EVIDENCE[level]; return <Badge tone={e.tone}>{e.text}</Badge> }

/** Registry status (di3/registry.py STATUS 1-5) mapped onto the five evidence labels used across the app. */
export function levelFromStatus(status: number, simulatedOnly = false): EvidenceLevel {
  if (simulatedOnly) return 'simulation';
  return status === 1 ? 'validated' : status === 2 ? 'preliminary' : status === 5 ? 'unavailable' : 'experimental';
}

export function Alert({ tone = 'info', title, children }: { tone?: 'info' | 'warn' | 'bad' | 'ok' | 'sim'; title?: ReactNode; children?: ReactNode }) {
  return (
    <div className={`alert ${tone}`} role={tone === 'bad' ? 'alert' : 'note'}>
      <span className="ic"><Icon name={tone === 'ok' ? 'ok' : tone === 'sim' ? 'sim' : tone} /></span>
      <div>{title && <p className="t">{title}</p>}{children}</div>
    </div>
  );
}

/** An API failure, readable by a researcher, with the technical detail one click away. */
export function ErrorBox({ error, what, onRetry }: { error?: ApiError; what?: string; onRetry?: () => void }) {
  if (!error) return null;
  return (
    <Alert tone="bad" title={what ? `${what} failed` : 'Request failed'}>
      <p>{error.message}{error.detailText ? `: ${error.detailText}` : ''}</p>
      <details><summary>Technical details</summary>
        <span className="mono xs">HTTP {error.status || 'none'}{error.requestId ? ` · request ${error.requestId}` : ''}</span>
      </details>
      {onRetry && <p><button className="btn sm" onClick={onRetry}><Icon name="refresh" size={14} />Try again</button></p>}
    </Alert>
  );
}

export function Loading({ label = 'Loading', lines = 0 }: { label?: string; lines?: number }) {
  if (lines) return <div className="stack" aria-busy="true" aria-label={label}>{Array.from({ length: lines }, (_, i) => <div key={i} className="skeleton" style={{ height: 14, width: `${90 - i * 12}%` }} />)}</div>;
  return <span className="row muted small" role="status"><span className="spinner" />{label}…</span>;
}

export function Empty({ children }: { children: ReactNode }) { return <div className="empty">{children}</div> }

export function NumberField({ id, label, unit, value, onChange, limit, hint, step, min, max, disabled, optional }: {
  id?: string; label: ReactNode; unit?: string; value: number; onChange: (v: number) => void; limit?: Limit; hint?: ReactNode;
  step?: number; min?: number; max?: number; disabled?: boolean; optional?: boolean;
}) {
  const auto = useId(); const fid = id ?? auto;
  const [text, setText] = useState<string | null>(null);
  const shown = text ?? (Number.isFinite(value) ? String(value) : '');
  const blankOk = optional && !Number.isFinite(value);
  const err = blankOk ? null : limit ? check(value, limit) : !Number.isFinite(value) ? 'enter a number' : null;
  return (
    <div className="field">
      <label htmlFor={fid}><span>{label}</span>{' '}{(unit ?? limit?.unit) && <span className="unit">{unit ?? limit?.unit}</span>}</label>
      <input id={fid} className="input" type="number" inputMode="decimal" value={shown} step={step ?? limit?.step ?? 'any'} min={min} max={max ?? limit?.max}
        disabled={disabled} aria-invalid={!!err} aria-describedby={err || hint ? `${fid}-d` : undefined}
        onChange={e => { setText(e.target.value); onChange(e.target.value === '' ? NaN : Number(e.target.value)) }}
        onBlur={() => setText(null)} />
      {(err || hint) && <div id={`${fid}-d`} className={err ? 'err' : 'hint'}>{err ?? hint}</div>}
    </div>
  );
}

/** Range input with a filled track. */
export function Slider({ value, min, max, step, onChange, id, label }: { value: number; min: number; max: number; step?: number; onChange: (v: number) => void; id?: string; label?: string }) {
  const p = Math.max(0, Math.min(1, (value - min) / (max - min))) * 100;
  return <input id={id} type="range" min={min} max={max} step={step} value={value} aria-label={label} style={{ '--p': `${p}%` } as React.CSSProperties} onChange={e => onChange(Number(e.target.value))} />;
}

/** An image that opens large. Escape, the button and a click outside close it. */
export function Zoomable({ src, alt }: { src: string; alt: string }) {
  const d = useRef<HTMLDialogElement>(null);
  return (
    <>
      <button type="button" className="zoomable" aria-label={`Enlarge: ${alt}`} onClick={() => d.current?.showModal()}><img src={src} alt={alt} loading="lazy" /></button>
      <dialog ref={d} className="lightbox" data-theme="dark" aria-label={alt} onClick={e => e.target === d.current && d.current?.close()}>
        <div className="row between"><span className="small">{alt}</span><button type="button" className="btn sm" onClick={() => d.current?.close()}>Close</button></div>
        <img src={src} alt="" loading="lazy" />
      </dialog>
    </>
  );
}

export function SelectField({ id, label, value, onChange, children, hint }: { id?: string; label: ReactNode; value: string; onChange: (v: string) => void; children: ReactNode; hint?: ReactNode }) {
  const auto = useId(); const fid = id ?? auto;
  return (
    <div className="field">
      <label htmlFor={fid}>{label}</label>
      <select id={fid} className="input" value={value} onChange={e => onChange(e.target.value)}>{children}</select>
      {hint && <div className="hint">{hint}</div>}
    </div>
  );
}

export function Segmented<T extends string>({ value, options, onChange, label }: { value: T; options: [T, string][]; onChange: (v: T) => void; label: string }) {
  return <div className="seg" role="group" aria-label={label}>{options.map(([v, t]) => <button key={v} type="button" aria-pressed={v === value} onClick={() => onChange(v)}>{t}</button>)}</div>;
}

export function Tabs<T extends string>({ value, options, onChange, label }: { value: T; options: [T, string][]; onChange: (v: T) => void; label: string }) {
  const bar = useRef<HTMLDivElement>(null);
  const ind = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const t = bar.current?.querySelector<HTMLElement>('[aria-selected=true]'); if (!t || !bar.current) return;
    const place = () => { if (ind.current) ind.current.style.transform = `translateX(${t.offsetLeft}px) scaleX(${t.offsetWidth})` };
    place(); document.fonts?.ready.then(place); // tab widths change when the font arrives
    bar.current.scrollTo?.({ left: t.offsetLeft - 24, behavior: 'smooth' });
  }, [value]);
  return (
    <div ref={bar} className="tabs" role="tablist" aria-label={label}
      onKeyDown={e => {
        const i = options.findIndex(o => o[0] === value), n = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (n) { e.preventDefault(); const next = (i + n + options.length) % options.length; onChange(options[next][0]); (e.currentTarget.children[next] as HTMLElement).focus() }
      }}>
      {options.map(([v, t]) => <button key={v} role="tab" type="button" aria-selected={v === value} tabIndex={v === value ? 0 : -1} onClick={() => onChange(v)}>{t}</button>)}
      <span ref={ind} className="ind" role="presentation" />
    </div>
  );
}

/** Where a number came from: an API endpoint, a result file or a model card. */
export function Provenance({ children }: { children: ReactNode }) {
  return <div className="prov"><span>Source</span>{children}</div>;
}

export function RunLink({ id }: { id?: string }) {
  if (!id) return null;
  return <span className="xs faint">Stored as run <Link to={`/runs?open=${id}`} className="mono">{id}</Link></span>;
}

export function KV({ rows }: { rows: [ReactNode, ReactNode][] }) {
  return <dl className="kv">{rows.map(([k, v], i) => <div key={i} style={{ display: 'contents' }}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>;
}

/** A command or hash that can be copied. */
export function Copy({ text, label }: { text: string; label: string }) {
  const [done, set] = useState(false);
  return <button type="button" className="copy" onClick={async () => { try { await navigator.clipboard.writeText(text); set(true); setTimeout(() => set(false), 1600) } catch { /* clipboard blocked: the text stays selectable */ } }}>
    <code>{text}</code><Icon name={done ? 'ok' : 'copy'} size={14} /><span className="sr-only" role="status">{done ? 'Copied' : label}</span></button>;
}

const REPO = 'https://github.com/parth18-ux/Nemesis';
export function Commit({ id }: { id?: string | null }) {
  return id ? <a className="mono" href={`${REPO}/commit/${id}`} target="_blank" rel="noreferrer">{id}</a> : <span className="faint">not committed yet</span>;
}
