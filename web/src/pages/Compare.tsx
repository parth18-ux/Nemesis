import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client';
import { ALL_MODELS, intervalOf, isV21, type ImpactIn, type ModelKey } from '../api/types';
import { IntervalRows } from '../charts/charts';
import { Alert, Empty, ErrorBox, EvidenceBadge, Loading, PageHead, Panel, RunLink } from '../components/ui';
import { MODEL_EVIDENCE, MODEL_LABEL } from '../features/fluids';
import { FluidFields, ImpactFields, impactErrors, SurfaceFields, toImpact, useImpact, useReference } from '../features/impact';
import { ReliabilityBadge } from '../features/PredictionView';
import { useAction, useQuery } from '../hooks/useApi';
import { fmt, sci, signed } from '../utils/format';

const TONE: Record<string, string> = { validated: 'var(--ok)', preliminary: 'var(--info)', experimental: 'var(--warn)' };

export default function Compare() {
  const { surf, release, fluids } = useReference();
  const health = useQuery('health', sg => api.health({ signal: sg }));
  const [s, set] = useImpact();
  const [models, setModels] = useState<ModelKey[]>(ALL_MODELS);
  const names = useMemo(() => Object.keys(release?.surfaces ?? surf.data ?? {}), [release, surf.data]);
  const custom = s.surface === 'custom';
  const errors = [...impactErrors(s, 'baseline'), ...(custom ? ['custom surfaces differ between the v2.1 and DI3 models; compare on a named surface'] : []),
    ...(models.length ? [] : ['choose at least one model'])];
  const cmp = useAction((signal, b: ImpactIn & { models: ModelKey[] }) => api.compare(b, { signal }));
  const asked = cmp.args?.[0].models ?? [];
  const submit = (e: React.FormEvent) => {
    e.preventDefault(); if (errors.length || cmp.busy) return;
    const b = toImpact(s, 'baseline'); delete b.model; cmp.run({ ...b, models });
  };
  const rows = cmp.data ?? [];
  const base = rows.find(r => r.model === 'baseline');
  return (
    <>
      <PageHead eyebrow="Models and surfaces" title="Model comparison">
        The same impact through every model. A single prediction cannot show that one model is better: that needs held-out
        evaluation, which is in <Link to="/validation">Experimental validation</Link>. Differences here are shown against the selected baseline.
      </PageHead>
      <div className="split">
        <form className="panel" onSubmit={submit} aria-label="Comparison inputs">
          <div className="panel-b stack">
            <fieldset className="fields">
              <legend>Models</legend>
              {ALL_MODELS.map(m => (
                <label key={m} className="check"><input type="checkbox" checked={models.includes(m)} onChange={e => setModels(x => e.target.checked ? ALL_MODELS.filter(k => x.includes(k) || k === m) : x.filter(k => k !== m))} />
                  <span>{MODEL_LABEL[m]} <EvidenceBadge level={MODEL_EVIDENCE[m].level} /></span></label>
              ))}
            </fieldset>
            <FluidFields s={s} set={set} fluids={fluids} />
            <SurfaceFields s={s} set={set} names={names} model="baseline" />
            <ImpactFields s={s} set={set} support={release?.support} />
            {errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
            <button className="btn primary block" disabled={!!errors.length || cmp.busy}>{cmp.busy ? <><span className="spinner" />Comparing</> : `Compare ${models.length} models`}</button>
          </div>
        </form>
        <div className="stack">
          <Panel title="Predictions with 90% intervals" sub="Colour = evidence level of the model">
            {cmp.error && <ErrorBox error={cmp.error} what="Comparison" />}
            {!cmp.data && !cmp.busy && !cmp.error && <Empty>Choose models and press Compare.</Empty>}
            {cmp.busy && !cmp.data && <Loading label="Running every model" lines={5} />}
            {rows.length > 0 && <div className={cmp.busy ? 'busy' : undefined}>
              <IntervalRows ariaLabel="Predicted beta max per model with 90% intervals" xLabel="βmax"
                rows={rows.map(r => { const iv = intervalOf(r); return { label: MODEL_LABEL[r.model], value: r.beta_max, lo: iv.lower, hi: iv.upper, tone: TONE[MODEL_EVIDENCE[r.model].level] } })}
                refLine={base ? { x: base.beta_max, label: 'baseline' } : undefined} />
              <RunLink id={cmp.runId} />
            </div>}
          </Panel>
          {rows.length > 0 && (
            <Panel title="Details" flush>
              <div tabIndex={0} className="table-wrap">
                <table className="tbl">
                  <thead><tr><th>Model</th><th>Evidence</th><th className="num">βmax</th><th className="num">90% interval</th><th className="num">Width</th><th className="num">Δ vs baseline</th><th>Reliability</th><th>Version</th></tr></thead>
                  <tbody>{rows.map(r => {
                    const iv = intervalOf(r);
                    return (
                      <tr key={r.model}>
                        <td>{MODEL_LABEL[r.model]}</td><td><EvidenceBadge level={MODEL_EVIDENCE[r.model].level} /></td>
                        <td className="num">{fmt(r.beta_max, 3)}</td><td className="num">{fmt(iv.lower, 3)} to {fmt(iv.upper, 3)}</td><td className="num">{fmt(iv.upper - iv.lower, 3)}</td>
                        <td className="num">{base ? (r.model === 'baseline' ? '·' : signed(r.beta_max - base.beta_max, 3)) : '–'}</td>
                        <td><ReliabilityBadge p={r} /></td>
                        <td className="mono xs">{isV21(r) ? `v${r.model_version}` : `DI3 unified ${health.data?.models.unified ?? ''}`}</td>
                      </tr>
                    );
                  })}</tbody>
                </table>
              </div>
              <div className="panel-b">
                {rows.some(r => r.reliability.reasons.length) && <details className="disclosure"><summary>Reliability reasons per model</summary>
                  <ul className="reason-list">{rows.filter(r => r.reliability.reasons.length).map(r => <li key={r.model}><strong>{MODEL_LABEL[r.model]}</strong>: {sci(r.reliability.reasons.join('; '))}</li>)}</ul></details>}
                <p className="xs faint" style={{ margin: 0 }}>Interval methods differ: v2.1 models use empirical cross-validation calibration; the DI3 model uses a per fluid calibrated quantile. Asked: {asked.map(m => MODEL_LABEL[m]).join(', ')}.</p>
              </div>
            </Panel>
          )}
        </div>
      </div>
    </>
  );
}
