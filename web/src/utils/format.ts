export const fmt = (x: number | null | undefined, d = 3) =>
  x === null || x === undefined || !Number.isFinite(x) ? '–' : x.toFixed(d);

/** Signed difference; a value that rounds to zero carries no sign. */
export const signed = (x: number, d = 3) => { const t = Math.abs(x).toFixed(d); return +t === 0 ? t : `${x > 0 ? '+' : '−'}${t}` };

/** API prose uses code-style names (beta_max, theta_adv, um); show the symbols. */
const SYMBOLS: [RegExp, string][] = [[/\bbeta_max\b/g, 'βmax'], [/\btheta_(adv|e|rec|s)\b/g, 'θ$1'], [/\bcos theta\b/g, 'cos θ'], [/\bln beta\b/g, 'ln β'], [/\bV_tex\b/g, 'Vtex'], [/(\d) ?um\b/g, '$1 µm'], [/\blambda\b/g, 'λ']];
export const sci = (s: string) => SYMBOLS.reduce((t, [a, b]) => t.replace(a, b), s);

/** Significant-figure formatting for dimensionless groups (Re 3055, We 47.5, Oh 0.00226). */
export function sig(x: number | null | undefined, n = 3) {
  if (x === null || x === undefined || !Number.isFinite(x)) return '–';
  if (x === 0) return '0';
  const a = Math.abs(x);
  if (a >= 10 ** n) return Math.round(x).toLocaleString('en-GB');
  if (a < 1e-3) return x.toExponential(n - 1);
  return Number(x.toPrecision(n)).toString();
}

export const pct = (x: number | null | undefined, d = 1) => x === null || x === undefined || !Number.isFinite(x) ? '–' : `${(x * 100).toFixed(d)}%`;

export const when = (unix: number) => new Date(unix * 1000).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });

export const ago = (unix: number) => {
  const s = Math.max(0, Date.now() / 1000 - unix);
  if (s < 60) return 'just now';
  if (s < 3600) return `${Math.floor(s / 60)} min ago`;
  if (s < 86400) return `${Math.floor(s / 3600)} h ago`;
  return `${Math.floor(s / 86400)} d ago`;
};

export function toCsv(rows: Record<string, unknown>[]): string {
  if (!rows.length) return '';
  const cols = Object.keys(rows[0]);
  const esc = (v: unknown) => { const s = v === null || v === undefined ? '' : String(v); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s };
  return [cols.join(','), ...rows.map(r => cols.map(c => esc(r[c])).join(','))].join('\n');
}

export function download(name: string, text: string, type = 'text/csv') {
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name;
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
