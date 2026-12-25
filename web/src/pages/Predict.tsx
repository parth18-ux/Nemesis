import { useMemo, useState } from 'react';
import { api } from '../api/client';
import { ALL_MODELS, type CurvePoint, type ImpactIn, type ModelKey, type Prediction } from '../api/types';
import { Legend, XYChart } from '../charts/charts';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, Loading, PageHead, Panel, RunLink, SelectField } from '../components/ui';
import { MODEL_EVIDENCE, MODEL_LABEL } from '../features/fluids';
import { FluidFields, ImpactFields, impactErrors, LiveGroups, SurfaceFields, toImpact, useImpact, useReference } from '../features/impact';
import { PredictionView } from '../features/PredictionView';
import { useAction } from '../hooks/useApi';
import { download, fmt } from '../utils/format';

export default function Predict() {
  const { meta, surf, release, fluids } = useReference();
  const [s, set] = useImpact();
  const [model, setModel] = useState<ModelKey>(() => (sessionStorage.getItem('model') as ModelKey) || 'baseline');
  const pick = (m: ModelKey) => { setModel(m); sessionStorage.setItem('model', m) };
  const names = useMemo(() => Object.keys(release?.surfaces ?? surf.data ?? {}), [release, surf.data]);
  const errors = impactErrors(s, model);
  const pred = useAction((signal, b: ImpactIn) => api.predict(b, { signal }));
  const curve = useAction((signal, b: ImpactIn & { V_min: number; V_max: number; n: number }) => api.curve(b, { signal }));
  const [asked, setAsked] = useState<{ body: ImpactIn; model: ModelKey } | null>(null);
  const support = release?.support;
  const stale = asked && JSON.stringify(asked.body) !== JSON.stringify(toImpact(s, model));

  const submit = async (e?: React.FormEvent) => {
    e?.preventDefault(); if (errors.length || pred.busy) return;
    const body = toImpact(s, model); setAsked({ body, model });
    const r = await pred.run(body);
    if (!r) return;
    const [lo, hi] = support?.V ?? [0.484, 1.711];
    if (s.surface === 'custom' && model !== 'unified_laan') { curve.reset(); return } // the curve endpoint takes named surfaces for v2.1 models
    curve.run({ ...body, V_min: Math.min(lo, s.V * 0.9), V_max: Math.max(hi, s.V * 1.1), n: 40 });
  };

  const p = pred.data as Prediction | undefined;
  return (
    <>
      <PageHead eyebrow="Predict" title="Prediction laboratory"
        actions={p && asked && <button className="btn sm" onClick={() => download(`prediction_${pred.runId ?? 'latest'}.json`, JSON.stringify({ request: asked.body, response: p, run_id: pred.runId }, null, 2), 'application/json')}>Export JSON</button>}>
        Maximum spreading ratio β<sub>max</sub> of a drop on a laser textured surface, with a calibrated 90% interval and a check of whether the
        inputs are inside the data the model has seen. Every prediction runs on the API and is stored in the run history.
      </PageHead>
      {meta.error && <ErrorBox error={meta.error} what="Loading fluids and surfaces" onRetry={meta.reload} />}
      <div className="split">
        <form className="panel" onSubmit={submit} aria-label="Prediction inputs">
          <div className="panel-b stack">
            <SelectField label="Model" value={model} onChange={v => pick(v as ModelKey)} hint={MODEL_EVIDENCE[model].note}>
              {ALL_MODELS.map(m => <option key={m} value={m}>{MODEL_LABEL[m]}{m === 'baseline' ? ' (default)' : ''}</option>)}
            </SelectField>
            <div className="row"><EvidenceBadge level={MODEL_EVIDENCE[model].level} />{model === 'unified_laan' ? <Badge tone="info" plain>DI3 service</Badge> : <Badge tone="muted" plain>Frozen v2.1</Badge>}</div>
            <hr className="rule" style={{ margin: 0 }} />
            <FluidFields s={s} set={set} fluids={fluids} />
            <SurfaceFields s={s} set={set} names={names} model={model} />
            <ImpactFields s={s} set={set} support={support} />
            <LiveGroups s={s} />
            {errors.length > 0 && <Alert tone="warn" title="Fix these inputs first"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
            <button className="btn primary block" type="submit" disabled={!!errors.length || pred.busy || meta.loading}>{pred.busy ? <><span className="spinner" />Predicting</> : 'Predict βmax'}</button>
          </div>
        </form>
        <div className="stack">
          <Panel title="Result" sub={asked ? `${MODEL_LABEL[asked.model]} · ${asked.body.surface}` : undefined}>
            {pred.error && <ErrorBox error={pred.error} what="Prediction" onRetry={() => submit()} />}
            {!p && !pred.busy && !pred.error && <Empty>Set the inputs and press <strong>Predict βmax</strong>. Nothing is computed in the browser.</Empty>}
            {pred.busy && !p && <Loading label="Asking the model" lines={4} />}
            {p && asked && <div style={{ opacity: pred.busy ? .55 : 1 }}>
              {stale && <div style={{ marginBottom: 12 }}><Alert tone="info">Inputs changed since this result. Press Predict to update it.</Alert></div>}
              <PredictionView p={p} modelKey={asked.model} runId={pred.runId} />
            </div>}
          </Panel>
          <CurvePanel pts={curve.data} busy={curve.busy} error={curve.error} runId={curve.runId} asked={asked} p={p}
            skipped={!!asked && asked.body.surface === 'custom' && asked.model !== 'unified_laan'} />
        </div>
      </div>
    </>
  );
}

function CurvePanel({ pts, busy, error, runId, asked, p, skipped }: { pts?: CurvePoint[]; busy: boolean; error?: import('../api/client').ApiError; runId?: string; asked: { body: ImpactIn; model: ModelKey } | null; p?: Prediction; skipped: boolean }) {
  const outside = pts?.filter(x => !x.within) ?? [];
  return (
    <Panel title="β_max against impact velocity" sub="POST /api/predict/curve · same fluid, surface and model; only V varies">
      {skipped && <Alert tone="info">The curve endpoint takes named surfaces for the v2.1 models. Choose the Unified + Laan model for a custom surface curve.</Alert>}
      {error && <ErrorBox error={error} what="Velocity curve" />}
      {!pts && !busy && !error && !skipped && <Empty>The curve appears after a prediction.</Empty>}
      {busy && !pts && <Loading label="Computing the curve" lines={3} />}
      {pts && pts.length > 0 && asked && (
        <div className="stack" style={{ opacity: busy ? .55 : 1 }}>
          <XYChart ariaLabel="Predicted maximum spreading ratio against impact velocity with 90% interval" xLabel="Impact velocity V (m/s)" yLabel="β_max"
            bands={[{ id: 'b', points: pts.map(x => [x.V, x.lower, x.upper]) }]}
            lines={[{ id: 'm', points: pts.map(x => [x.V, x.beta_max]) }]}
            points={[
              ...outside.map(x => ({ x: x.V, y: x.beta_max, r: 3, color: 'var(--warn)', label: 'outside the validated domain' })),
              ...(p ? [{ x: asked.body.V, y: p.beta_max, r: 6, color: 'var(--fg)', label: 'this prediction' }] : []),
            ]}
            vline={{ x: asked.body.V, label: `V = ${fmt(asked.body.V, 2)}` }}
            tip={v => { const q = pts.reduce((a, b) => Math.abs(b.V - v) < Math.abs(a.V - v) ? b : a); return <>V {fmt(q.V, 3)} m/s<br />β {fmt(q.beta_max, 3)} [{fmt(q.lower, 3)}, {fmt(q.upper, 3)}]{q.within ? '' : <><br />outside validated domain</>}</> }} />
          <div className="row between">
            <Legend items={[{ label: 'Predicted βmax', color: 'var(--accent)' }, { label: '90% interval', color: 'var(--band)' }, { label: 'Outside validated domain', color: 'var(--warn)' }]} />
            <RunLink id={runId} />
          </div>
          {outside.length > 0 && <p className="xs faint" style={{ margin: 0 }}>{outside.length} of {pts.length} points fall outside the domain the model was checked on; treat them as extrapolation.</p>}
        </div>
      )}
    </Panel>
  );
}
