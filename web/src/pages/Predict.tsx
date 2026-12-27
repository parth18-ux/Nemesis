import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client';
import { ALL_MODELS, intervalOf, isV21, type ComparedPrediction, type CurvePoint, type ImpactIn, type ModelKey, type Prediction } from '../api/types';
import { IntervalRows, Legend, XYChart } from '../charts/charts';
import { Icon } from '../components/Icon';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, Loading, PageHead, Panel, RunLink, SelectField } from '../components/ui';
import { MODEL_EVIDENCE, MODEL_LABEL } from '../features/fluids';
import { FluidFields, fluidOf, ImpactFields, impactErrors, LiveGroups, SurfaceFields, toImpact, useImpact, useMeasured, useReference } from '../features/impact';
import { PredictionView } from '../features/PredictionView';
import { useAction } from '../hooks/useApi';
import { download, fmt } from '../utils/format';

/** Everything but the speed: the velocity curve stays valid while only V moves. */
const curveKey = (b: ImpactIn) => JSON.stringify({ ...b, V: 0 });

export default function Predict() {
  const { meta, surf, release, fluids } = useReference();
  const [s, set] = useImpact();
  const [model, setModel] = useState<ModelKey>(() => (sessionStorage.getItem('model') as ModelKey) || 'baseline');
  const pick = (m: ModelKey) => { setModel(m); sessionStorage.setItem('model', m) };
  const names = useMemo(() => Object.keys(release?.surfaces ?? surf.data ?? {}), [release, surf.data]);
  const errors = impactErrors(s, model);
  const pred = useAction((signal, b: ImpactIn) => api.predict(b, { signal }));
  const curve = useAction((signal, b: ImpactIn & { V_min: number; V_max: number; n: number }) => api.curve(b, { signal }));
  const asked = pred.args && { body: pred.args[0], model: pred.args[0].model! };
  const cmp = useAction((signal, b: ImpactIn & { models: ModelKey[] }) => api.compare(b, { signal }));
  const [live, setLive] = useState(false);
  const support = release?.support;
  const stale = asked && JSON.stringify(asked.body) !== JSON.stringify(toImpact(s, model));

  const submit = async (e?: React.FormEvent) => {
    e?.preventDefault(); if (errors.length || (e && pred.busy)) return;
    const body = toImpact(s, model), same = !!curve.data && !!curve.args && curveKey(curve.args[0]) === curveKey({ ...body, V_min: curve.args[0].V_min, V_max: curve.args[0].V_max, n: 40 } as ImpactIn) && s.V >= curve.args[0].V_min && s.V <= curve.args[0].V_max;
    if (!same) curve.reset();
    const r = await pred.run(body);
    if (!r || same) return;
    const [lo, hi] = support?.V ?? [0.484, 1.711];
    if (s.surface === 'custom' && model !== 'unified_laan') return // the curve endpoint takes named surfaces for v2.1 models
    curve.run({ ...body, V_min: Math.min(lo, s.V * 0.9), V_max: Math.max(hi, s.V * 1.1), n: 40 });
  };

  // live mode: a change is sent after the inputs rest for a moment, and a newer request cancels the older one
  const key = JSON.stringify(toImpact(s, model));
  useEffect(() => { if (!live || !stale || errors.length) return; const t = setTimeout(() => submit(), 450); return () => clearTimeout(t) }, [key, live]); // eslint-disable-line react-hooks/exhaustive-deps

  const p = pred.data as Prediction | undefined;
  return (
    <>
      <PageHead eyebrow="Laboratory 2" title="Prediction laboratory"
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
            <FluidFields s={s} set={set} fluids={fluids} />
            <SurfaceFields s={s} set={set} names={names} model={model} />
            <ImpactFields s={s} set={set} support={support} />
            <LiveGroups s={s} />
            {errors.length > 0 && <Alert tone="warn" title="Fix these inputs first"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
            <label className="check"><input type="checkbox" checked={live} onChange={e => setLive(e.target.checked)} /><span>Update while I change the inputs</span></label>
            <button className="btn primary block" type="submit" disabled={!!errors.length || pred.busy || meta.loading}>{pred.busy ? <><span className="spinner" />Predicting</> : 'Predict βmax'}</button>
          </div>
        </form>
        <div className="stack">
          <Panel title="Result" sub={asked ? `${MODEL_LABEL[asked.model]} · ${asked.body.surface}` : undefined}>
            {pred.error && <ErrorBox error={pred.error} what="Prediction" onRetry={() => submit()} />}
            {!p && !pred.busy && !pred.error && <Empty>Set the inputs and press <strong>Predict βmax</strong>. Nothing is computed in the browser.</Empty>}
            {pred.busy && !p && <Loading label="Asking the model" lines={4} />}
            {p && asked && <div className={pred.busy ? 'busy' : undefined}>
              {stale && !live && <div style={{ marginBottom: 12 }}><Alert tone="info">Inputs changed since this result. Press Predict to update it.</Alert></div>}
              <PredictionView p={p} modelKey={asked.model} runId={pred.runId} D_mm={asked.body.D_mm} />
              <dl className="more-out"><div><dt>Contact time</dt><dd>Not returned by this model. <Link to="/physics">See measured values</Link></dd></div><div><dt>Rebound or splash</dt><dd>Not returned by this model. <Link to="/phenomena">See what is supported</Link></dd></div></dl>
            </div>}
          </Panel>
          <CurvePanel pts={curve.data} busy={curve.busy} error={curve.error} runId={curve.runId} asked={asked} p={p} fluid={asked && fluidOf(asked.body, fluids)?.key}
            skipped={!!asked && asked.body.surface === 'custom' && asked.model !== 'unified_laan'} />
          {p && asked && <Panel title="Every model on this impact" sub="POST /api/compare" actions={<button className="btn sm" disabled={cmp.busy || asked.body.surface === 'custom'} onClick={() => { const b = { ...asked.body }; delete b.model; cmp.run({ ...b, models: ALL_MODELS }) }}>{cmp.busy ? <><span className="spinner" />Running</> : 'Run all six'}</button>}>
            {cmp.error && <ErrorBox error={cmp.error} what="Comparison" />}
            {asked.body.surface === 'custom' ? <p className="muted small">Custom surfaces are described differently in the two model families, so the comparison needs a named surface.</p>
              : !cmp.data ? <Empty>Run the same inputs through all six models.</Empty> : <Models rows={cmp.data} busy={cmp.busy} old={JSON.stringify({ ...cmp.args![0], models: 0 }) !== JSON.stringify({ ...asked.body, model: undefined, models: 0 })} />}
          </Panel>}
        </div>
      </div>
    </>
  );
}

function Models({ rows, busy, old }: { rows: ComparedPrediction[]; busy: boolean; old: boolean }) {
  const base = rows.find(r => r.model === 'baseline');
  return <div className={`stack${busy ? ' busy' : ''}`}>
    {old && <Alert tone="info">These answers belong to earlier inputs. Run all six again.</Alert>}
    <IntervalRows ariaLabel="Predicted beta max per model with 90% intervals" xLabel="βmax" refLine={base && { x: base.beta_max, label: 'baseline' }}
      rows={rows.map(r => { const i = intervalOf(r); return { label: MODEL_LABEL[r.model], value: r.beta_max, lo: i.lower, hi: i.upper, tone: r.model === 'baseline' ? undefined : isV21(r) ? 'var(--electric)' : 'var(--series-2)' } })} />
    <div className="row between"><span className="small muted">Agreement between models is not accuracy.</span><Link className="more" to="/validation">See how each one tested <Icon name="arrow" size={15} /></Link></div></div>;
}

function CurvePanel({ pts, busy, error, runId, asked, p, skipped, fluid }: { fluid?: string; pts?: CurvePoint[]; busy: boolean; error?: import('../api/client').ApiError; runId?: string; asked?: { body: ImpactIn; model: ModelKey }; p?: Prediction; skipped: boolean }) {
  const outside = pts?.filter(x => !x.within) ?? [], m = useMeasured(asked?.body.surface, fluid), D = asked?.body.D_mm ?? 0;
  const near = (m.data ?? []).filter(x => Math.abs(x.D * 1000 / D - 1) <= .03); // the curve holds D₀ fixed, so only drops of about that size belong on it
  const sizes = (m.data ?? []).map(x => x.D * 1000), off = sizes.length > 0 && (D < Math.min(...sizes) || D > Math.max(...sizes));
  return (
    <Panel title="βmax against impact velocity" sub="POST /api/predict/curve · same fluid, surface and model; only V varies">
      {skipped && <Alert tone="info">The curve endpoint takes named surfaces for the v2.1 models. Choose the Unified + Laan model for a custom surface curve.</Alert>}
      {error && <ErrorBox error={error} what="Velocity curve" />}
      {!pts && !busy && !error && !skipped && <Empty>The curve appears after a prediction.</Empty>}
      {busy && !pts && <Loading label="Computing the curve" lines={3} />}
      {pts && pts.length > 0 && asked && (
        <div className={`stack${busy ? ' busy' : ''}`}>
          <XYChart ariaLabel="Predicted maximum spreading ratio against impact velocity with 90% interval" xLabel="Impact velocity V (m/s)" yLabel="βmax"
            bands={[{ id: 'b', points: pts.map(x => [x.V, x.lower, x.upper]) }]}
            lines={[{ id: 'm', points: pts.map(x => [x.V, x.beta_max]) }]}
            points={[
              ...near.map(x => ({ x: x.V, y: x.beta, r: 4, color: 'var(--measured)', hollow: true, label: 'measured' })),
              ...outside.map(x => ({ x: x.V, y: x.beta_max, r: 3, color: 'var(--warn)', label: 'outside the validated domain' })),
              ...(p ? [{ x: asked.body.V, y: p.beta_max, r: 6, color: 'var(--fg)', label: 'this prediction' }] : []),
            ]}
            vline={{ x: asked.body.V, label: `V = ${fmt(asked.body.V, 2)}` }}
            tip={v => { const c = near.reduce<(typeof near)[number] | undefined>((a, b) => !a || Math.abs(b.V - v) < Math.abs(a.V - v) ? b : a, undefined), q = pts.reduce((a, b) => Math.abs(b.V - v) < Math.abs(a.V - v) ? b : a); return <>V {fmt(q.V, 3)} m/s<br />β {fmt(q.beta_max, 3)} [{fmt(q.lower, 3)}, {fmt(q.upper, 3)}]{q.within ? '' : <><br />outside validated domain</>}{c && Math.abs(c.V - v) < .03 && <><br />measured {fmt(c.beta, 3)} at {fmt(c.V, 3)}</>}</> }} />
          <div className="row between">
            <Legend items={[{ label: 'Predicted βmax', color: 'var(--accent)' }, { label: '90% interval', color: 'var(--band)' }, ...(near.length ? [{ label: `Measured (${near.length})`, color: 'var(--measured)' }] : []), ...(outside.length ? [{ label: 'Outside validated domain', color: 'var(--warn)' }] : [])]} />
            <RunLink id={runId} />
          </div>
          <p className="xs faint" style={{ margin: 0 }}>{near.length ? 'Measured points: same surface and fluid, drop size within 3% (Može et al.). The model was trained on them, so this is not a test. The test is in Experimental validation.' : 'No measured impact matches this fluid, surface and drop size, so none is drawn.'}</p>
          {off && <Alert tone="warn">With this fluid and surface, drops between {fmt(Math.min(...sizes), 2)} and {fmt(Math.max(...sizes), 2)} mm were measured. Yours is {fmt(D, 2)} mm. The reliability check looks at each input on its own, so it does not catch this combination.</Alert>}
          {outside.length > 0 && <p className="xs faint" style={{ margin: 0 }}>{outside.length} of {pts.length} points fall outside the domain the model was checked on; treat them as extrapolation.</p>}
        </div>
      )}
    </Panel>
  );
}
