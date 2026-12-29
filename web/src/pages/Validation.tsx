import { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { api } from '../api/client';
import type { GroupKey, LeaderRow, Metrics, Split, Validation as V } from '../api/types';
import { Bars, Legend, ticks, XYChart } from '../charts/charts';
import { Alert, Badge, Commit, Copy, ErrorBox, KV, Loading, Num, PageHead, Panel, Provenance, Segmented, SelectField, Stat, Tabs } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { download, fmt, pct, signed, toCsv } from '../utils/format';

const TABS: [Split, string][] = [['loso', 'Unseen surface'], ['lofo', 'Unseen fluid'], ['losfo', 'Both unseen'], ['refh', 'Smooth plate'], ['external', 'Other datasets']];
type M = 'rmse' | 'bias' | 'coverage90';
const METRIC: Record<M, string> = { rmse: 'RMSE', bias: 'Bias', coverage90: '90% coverage' };
export const mean = (v: number[]) => v.reduce((a, b) => a + b, 0) / v.length;

/** Counts of errors in equal bins over the full range. */
export function histogram(v: number[], bins = 31): { x: number; w: number; n: number }[] {
  const m = Math.max(...v.map(Math.abs)) || 1, w = 2 * m / bins, n = Array<number>(bins).fill(0);
  v.forEach(e => n[Math.min(bins - 1, Math.floor((e + m) / w))]++);
  return n.map((k, i) => ({ x: -m + (i + .5) * w, w, n: k }));
}

export default function Validation() {
  const [q, setQ] = useSearchParams();
  const split = (TABS.some(t => t[0] === q.get('split')) ? q.get('split') : 'loso') as Split;
  const ix = useQuery('validation', s => api.validationIndex({ signal: s })), info = ix.data?.[split];
  const model = info && (q.get('model')! in info.models ? q.get('model')! : Object.keys(info.models)[0]);
  const v = useQuery(model ? `validation:${split}:${model}` : null, s => api.validation(split, model, { signal: s }));
  const d = v.data?.split === split && v.data.model === model ? v.data : undefined;
  return (
    <>
      <PageHead eyebrow="Laboratory 3" title="Experimental validation">
        Every point here was predicted by a model that had not seen it, then compared with the measurement. Four ways of hiding data, plus other datasets, each with its own record.
      </PageHead>
      <Across />
      <Tabs label="Validation split" value={split} onChange={t => setQ({ split: t }, { replace: true })} options={TABS} />
      {ix.error && <ErrorBox error={ix.error} what="Validation index" onRetry={ix.reload} />}
      {info && <div className="split-def">
        <div><h2>{info.label}</h2><p>{info.definition}</p>
          <div className="flow" aria-label="Split definition"><span><small>Fitted on</small>{info.train}</span><i aria-hidden="true" /><span><small>Tested on</small>{info.test}</span></div></div>
        <SelectField label="Model" value={model!} onChange={m => setQ({ split, model: m }, { replace: true })}>{Object.entries(info.models).map(([k, t]) => <option key={k} value={k}>{t}</option>)}</SelectField>
      </div>}
      {v.error && <ErrorBox error={v.error} what="Validation result" onRetry={v.reload} />}
      {!d && !v.error && !ix.error && <Panel><Loading label="Loading held-out predictions" lines={6} /></Panel>}
      {d && info && <Result key={split} d={d} limits={info.limits} />}
    </>
  );
}

/** The same models under each split, so the splits are never read as one number. */
function Across() {
  const lb = useQuery('leaderboard', s => api.leaderboard({ signal: s })), [base, setBase] = useState<'p5_unified_laan' | 'v21_baseline_refit'>('v21_baseline_refit');
  const r = lb.data?.rows, get = (sp: LeaderRow['split']) => r?.find(x => x.target === 'beta' && x.split === sp && x.model.split('__')[0] === base);
  const loso = get('LOSO'), rows = [['Unseen surface', loso?.rmse], ['Smooth plate', loso?.refh_rmse], ['Unseen fluid', get('LOFO')?.rmse], ['Both unseen', get('LOSFO')?.rmse]].filter((x): x is [string, number] => typeof x[1] === 'number');
  return (
    <Panel title="One model, four tests" sub="RMSE in units of βmax. Lower is better. The harder the test, the larger the error."
      actions={<Segmented label="Model" value={base} onChange={setBase} options={[['v21_baseline_refit', 'Baseline'], ['p5_unified_laan', 'Unified + Laan']]} />}>
      {lb.error && <ErrorBox error={lb.error} what="Leaderboard" onRetry={lb.reload} />}{lb.loading && !r && <Loading lines={4} />}
      {rows.length > 0 && <><Bars ariaLabel="RMSE of one model under each validation split" rows={rows.map(([label, value], i) => ({ label, value, highlight: !i, tone: i ? 'var(--electric)' : undefined }))} max={.1} format={x => fmt(x, 4)} />
        <Provenance><code>/api/leaderboard</code></Provenance></>}
    </Panel>
  );
}

function CI({ m, d }: { m: 'rmse' | 'mae' | 'bias'; d: V }) { return <>{d.ci95 ? `95% CI ${(m === 'bias' ? signed : fmt)(d.ci95[m][0], 4)} to ${(m === 'bias' ? signed : fmt)(d.ci95[m][1], 4)}` : 'no interval: fewer than 3 groups'}</> }

function Result({ d, limits }: { d: V; limits: string[] }) {
  const [by, setBy] = useState<GroupKey>(d.group_by), [metric, setMetric] = useState<M>('rmse'), [pick, setPick] = useState<string>('');
  const { measured: y, predicted: p } = d.rows, g = d.rows[by], e = useMemo(() => y.map((v, i) => p[i] - v), [y, p]);
  const on = (i: number) => !pick || g[i] === pick;
  const pts = (yy: number[], xx: number[]) => { const o = xx.map((x, i) => ({ x, y: yy[i], r: pick && on(i) ? 3.4 : 2.6, color: on(i) ? pick ? 'var(--electric)' : 'var(--accent)' : 'var(--line-strong)', label: `${d.rows.surface[i]}, ${d.rows.fluid[i]}`, k: on(i) ? 1 : 0 })); return o.sort((a, b) => a.k - b.k) };
  const lo = Math.min(...y, ...p) - .1, hi = Math.max(...y, ...p) + .1, h = useMemo(() => histogram(e.filter((_, i) => on(i))), [e, pick, by]); // eslint-disable-line react-hooks/exhaustive-deps
  const m = d.metrics, rec = d.record, groups = [...d.groups[by]].sort((a, b) => metric === 'coverage90' ? (a.coverage90 ?? 0) - (b.coverage90 ?? 0) : Math.abs(b[metric]!) - Math.abs(a[metric]!));
  const val = (x: Metrics) => x[metric], name = `${d.split}_${d.model}`;
  const hasCov = m.coverage90 !== null;
  return (
    <div className="stack tab-body">
      <div className="cells big">
        <Stat k="RMSE" v={<Num v={m.rmse} d={4} testid="v-rmse" />} s={<CI m="rmse" d={d} />} /><Stat k="MAE" v={<Num v={m.mae} d={4} />} s={<CI m="mae" d={d} />} />
        <Stat k="R²" v={m.r2 === null ? '–' : <Num v={m.r2} d={4} />} s={m.r2 !== null && m.r2 < 0 ? 'worse than predicting the mean' : 'share of variance explained'} /><Stat k="Bias" v={signed(m.bias, 4)} s={<CI m="bias" d={d} />} />
        <Stat k="Inside 90% interval" v={hasCov ? <Num v={m.coverage90!} f={x => pct(x, 1)} /> : '–'} s={hasCov ? 'model spread before recalibration' : 'this model gives no interval'} /><Stat k="Impacts" v={m.n.toLocaleString('en-GB')} s={d.ci95 ? `${d.ci95.groups} ${d.ci95.unit}s resampled` : rec.kind} />
      </div>
      {rec.fitted && <Alert tone={m.r2 !== null && m.r2 < .6 ? 'warn' : 'info'}>{rec.fitted}</Alert>}
      <div className="row between filter"><Segmented label="Group by" value={by} onChange={b => { setBy(b); setPick('') }} options={[['surface', 'By surface'], ['fluid', 'By fluid']]} />
        <div className="chips" role="group" aria-label="Highlight a group">{['', ...d.groups[by].map(x => x.group)].map(k => <button key={k} type="button" aria-pressed={pick === k} onClick={() => setPick(k)}>{k || 'All'}</button>)}</div></div>
      <div className="grid g2" style={{ alignItems: 'start' }}>
        <Panel title="Predicted against measured" sub={`${pick || 'All groups'} · the dashed line is a perfect prediction`}>
          <XYChart ariaLabel="Predicted against measured maximum spreading ratio with identity line" xLabel="Measured βmax" yLabel="Predicted βmax" height={380} xDomain={[lo, hi]} yDomain={[lo, hi]} points={pts(p, y)}
            lines={[{ id: 'one', points: [[lo, lo], [hi, hi]], color: 'var(--fg-muted)', dash: '5 4', width: 1.4 }]} />
        </Panel>
        <Panel title="Residuals" sub="Predicted minus measured. A trend means a systematic error.">
          <XYChart ariaLabel="Residuals against predicted maximum spreading ratio" xLabel="Predicted βmax" yLabel="Error" height={380} points={pts(e, p)} hline={{ y: 0 }} />
        </Panel>
        <Panel title="Error distribution" sub={`${h.reduce((a, b) => a + b.n, 0).toLocaleString('en-GB')} impacts${pick ? ` · ${pick}` : ''} · amber too low, blue too high`}><Histogram bins={h} centre={mean(e.filter((_, i) => on(i)))} /></Panel>
        <Panel title={`${METRIC[metric]} by ${by}`} sub="Worst first" actions={<Segmented label="Metric" value={metric} onChange={setMetric} options={(Object.keys(METRIC) as M[]).filter(k => k !== 'coverage90' || hasCov).map(k => [k, METRIC[k]])} />}>
          <Bars ariaLabel={`${METRIC[metric]} by ${by}`} max={metric === 'coverage90' ? 1 : undefined} target={metric === 'coverage90' ? .9 : undefined}
            rows={groups.map(x => ({ label: `${x.group} (${x.n})`, value: Math.abs(val(x) ?? 0), highlight: x.group === pick || !pick, tone: metric === 'bias' && x.bias < 0 ? 'var(--warn)' : metric === 'coverage90' && (x.coverage90 ?? 1) < .8 ? 'var(--warn)' : undefined, text: metric === 'coverage90' ? pct(x.coverage90, 0) : metric === 'bias' ? signed(x.bias, 3) : fmt(x.rmse, 3) }))} />
          {metric === 'bias' && <Legend items={[{ label: 'Predicts too much', color: 'var(--accent)' }, { label: 'Predicts too little', color: 'var(--warn)' }]} />}
        </Panel>
      </div>
      <div className="grid g2" style={{ alignItems: 'start' }}>
        <Panel title="Where it fails" sub="The eight largest errors" flush><div tabIndex={0} className="table-wrap"><table className="tbl"><caption className="sr-only">Largest errors</caption><thead><tr><th>Surface</th><th>Fluid</th><th className="num">Measured</th><th className="num">Predicted</th><th className="num">Error</th></tr></thead>
          <tbody>{d.worst.map((w, i) => <tr key={i}><td>{w.surface}</td><td>{w.fluid}</td><td className="num">{fmt(w.measured, 3)}</td><td className="num">{fmt(w.predicted, 3)}</td><td className="num">{signed(w.error, 3)}</td></tr>)}</tbody></table></div>
          <div className="panel-b"><h3 className="small">Limits of this test</h3><ul className="small muted lim">{limits.map(l => <li key={l}>{l}</li>)}</ul></div></Panel>
        <Panel title="Validation record" sub="Everything needed to repeat this result" actions={<button className="btn sm" onClick={() => download(`${name}.csv`, toCsv(y.map((v, i) => ({ surface: d.rows.surface[i], fluid: d.rows.fluid[i], measured: v, predicted: p[i] }))))}>Export CSV</button>}>
          <div className="row" style={{ marginBottom: 14 }}><Badge tone={rec.kind === 'experimental' ? 'ok' : rec.kind === 'digitised' ? 'warn' : 'sim'}>{rec.kind} data</Badge>{d.model.startsWith('cfd') && <Badge tone="sim">Simulated prediction</Badge>}</div>
          <KV rows={[['Dataset', <Link key="d" to="/dashboard#datasets">{rec.citation}</Link>], ['Result file', rec.file], ['File SHA-256', rec.file_sha256.slice(0, 16)], ['Commit', <Commit key="c" id={rec.commit} />],
            ['Configuration', rec.config ? JSON.stringify(rec.config) : 'in the file above'], ...(rec.code_sha256 ? [['Code SHA-256', rec.code_sha256.slice(0, 16)] as [string, string]] : []), ...(rec.env ? [['Environment', `Python ${rec.env.python}, NumPy ${rec.env.numpy}`] as [string, string]] : []),
            ...(d.ci95 ? [['Interval', `${d.ci95.draws} resamples of whole ${d.ci95.unit}s, seed ${d.ci95.seed}`] as [string, string]] : [])]} />
          <div style={{ marginTop: 16 }}><div className="small muted" style={{ marginBottom: 6 }}>Reproduce</div><Copy text={rec.reproduce} label="Copy the command" /></div>
        </Panel>
      </div>
    </div>
  );
}

function Histogram({ bins, centre }: { bins: { x: number; w: number; n: number }[]; centre: number }) {
  const W = 620, H = 300, l = 44, b = 42, top = Math.max(...bins.map(k => k.n)) * 1.12, m = bins.at(-1)!.x + bins[0].w / 2, X = (v: number) => l + (v + m) / (2 * m) * (W - l - 12), Y = (n: number) => H - b - n / top * (H - b - 14);
  return (
    <svg className="chart hist" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Histogram of errors, mean ${signed(centre, 4)}`}>
      <g className="grid">{ticks(0, top, 4).map(n => <g key={n}><line x1={l} x2={W - 12} y1={Y(n)} y2={Y(n)} /><text x={l - 8} y={Y(n) + 4} textAnchor="end">{n}</text></g>)}{ticks(-m, m, 5).map(v => <text key={v} x={X(v)} y={H - b + 17} textAnchor="middle">{+v.toFixed(3)}</text>)}</g>
      {bins.map((k, i) => <rect key={i} x={X(k.x - k.w / 2) + 1} width={Math.max(1, X(k.w) - X(0) - 2)} y={Y(k.n)} height={H - b - Y(k.n)} fill={k.x < 0 ? 'var(--warn)' : 'var(--accent)'}><title>{k.n} impacts near {signed(k.x, 3)}</title></rect>)}
      <line x1={X(centre)} x2={X(centre)} y1={10} y2={H - b} stroke="var(--fg)" strokeDasharray="4 3" /><text x={X(centre) + 6} y={18} style={{ fill: 'var(--fg)' }}>mean {signed(centre, 4)}</text>
      <text className="axis-label" x={(l + W) / 2} y={H - 6} textAnchor="middle">Predicted minus measured βmax</text>
    </svg>
  );
}
