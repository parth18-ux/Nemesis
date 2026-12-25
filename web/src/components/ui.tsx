import { useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import type { ApiError } from '../api/client';
import { check, type Limit } from '../features/fluids';
import type { EvidenceLevel } from '../features/fluids';
import { Icon } from './Icon';

export function PageHead({ eyebrow, title, children, actions }: { eyebrow?: string; title: string; children?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="page-head">
      <div>{eyebrow && <div className="eyebrow">{eyebrow}</div>}<h1>{title}</h1>{children && <p>{children}</p>}</div>
      {actions && <div className="row">{actions}</div>}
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
  useEffect(() => { bar.current?.querySelector('[aria-selected=true]')?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' }) }, [value]);
  return (
    <div ref={bar} className="tabs" role="tablist" aria-label={label}
      onKeyDown={e => {
        const i = options.findIndex(o => o[0] === value), n = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (n) { e.preventDefault(); const next = (i + n + options.length) % options.length; onChange(options[next][0]); (e.currentTarget.children[next] as HTMLElement).focus() }
      }}>
      {options.map(([v, t]) => <button key={v} role="tab" type="button" aria-selected={v === value} tabIndex={v === value ? 0 : -1} onClick={() => onChange(v)}>{t}</button>)}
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
