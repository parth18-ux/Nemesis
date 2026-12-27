import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { api } from '../api/client';
import { ALL_MODELS, intervalOf, withinDomain, type ImpactIn, type ModelKey, type Prediction } from '../api/types';
import { Icon } from '../components/Icon';
import { Alert, Badge, ErrorBox, EvidenceBadge, Loading, Num, PageHead, Panel, Provenance, RunLink, SelectField, Stat } from '../components/ui';
import { DropScene } from '../features/DropScene';
import { MODEL_EVIDENCE, MODEL_LABEL } from '../features/fluids';
import { FluidFields, fluidOf, ImpactFields, impactErrors, SurfaceFields, toImpact, useImpact, useMeasured, useReference, type Measured } from '../features/impact';
import { ReliabilityBadge } from '../features/PredictionView';
import { useAction, useQuery } from '../hooks/useApi';
import { fmt, pct, sci, sig } from '../utils/format';

const CLASSES: [string, string][] = [['newtonian', 'Newtonian (water, glycerol)'], ['shear_thinning', 'Shear thinning (xanthan)'], ['shear_thickening', 'Shear thickening'], ['viscoelastic', 'Viscoelastic (polymer)'], ['yield_stress', 'Yield stress (gel)']];

/** Measured impacts closest to the requested D₀ and V, both relative. */
export const nearest = (rows: Measured[], D_mm: number, V: number, n = 5) =>
  [...rows].sort((a, b) => Math.hypot(a.D * 1000 / D_mm - 1, a.V / V - 1) - Math.hypot(b.D * 1000 / D_mm - 1, b.V / V - 1)).slice(0, n);

export default function Physics() {
  const { meta, surf, release, fluids } = useReference();
  const [s, set] = useImpact(), [model, setModel] = useState<ModelKey>('baseline'), [cls, setCls] = useState('newtonian'), [runs, setRuns] = useState(0);
  const route = useQuery(`route:${cls}`, x => api.route('spreading', cls, { signal: x }));
  const names = useMemo(() => Object.keys(release?.surfaces ?? surf.data ?? {}), [release, surf.data]);
  const pred = useAction((signal, b: ImpactIn) => api.predict(b, { signal }));
  const errors = impactErrors(s, model), refused = route.data && !route.data.ok, sup = release?.support;
  const p = pred.data as Prediction | undefined, asked = pred.args?.[0], iv = p && intervalOf(p);
  const stale = !!asked && JSON.stringify(asked) !== JSON.stringify(toImpact(s, model));
  // the scene shows the finished run; before that, the form
  const shown = asked && p ? asked : { ...toImpact(s, model) };
  const near = useMeasured(shown.surface, fluidOf(shown, fluids)?.key), close = near.data ? nearest(near.data, shown.D_mm, shown.V) : [];
  const geo = shown.surface === 'custom' ? { spacing: shown.spacing ?? 300, depth: shown.depth ?? shown.depth_um ?? 25, phi: shown.phi ?? .5 } : release?.surfaces[shown.surface];
  const submit = async (e: React.FormEvent) => { e.preventDefault(); if (errors.length || refused || pred.busy) return; if (await pred.run(toImpact(s, model))) setRuns(n => n + 1) };

  const inside = (k: string, v: number) => !!sup?.[k] && v >= sup[k][0] && v <= sup[k][1];
  const ranges: [string, string, boolean, string][] = sup ? [
    ['V', 'Impact velocity', inside('V', s.V), `${sig(sup.V[0])} to ${sig(sup.V[1])} m/s`], ['D', 'Drop diameter', inside('D', s.D_mm / 1000), `${sig(sup.D[0] * 1000)} to ${sig(sup.D[1] * 1000)} mm`],
    ['mu', 'Viscosity', inside('mu', +(s.mu_mPas / 1000).toPrecision(9)), `${sig(sup.mu[0] * 1000)} to ${sig(sup.mu[1] * 1000)} mPa·s`], ['sigma', 'Surface tension', inside('sigma', +(s.sigma_mNm / 1000).toPrecision(9)), `${sig(sup.sigma[0] * 1000)} to ${sig(sup.sigma[1] * 1000)} mN/m`],
    ['surface', 'Surface', s.surface !== 'custom' && s.surface !== 'REF-H', '12 laser textured plates'],
  ] : [];
  const out = ranges.filter(r => !r[2]).length;
  return (
    <>
      <PageHead eyebrow="Laboratory 1" title="Droplet physics laboratory">
        Follow one impact from approach to rebound. The motion is a drawing. The widest spread comes from the model when you run a scenario, and the contact time comes from measured impacts.
      </PageHead>
      {meta.error && <ErrorBox error={meta.error} what="Loading fluids and surfaces" onRetry={meta.reload} />}
      <div className="split">
        <form className="panel" onSubmit={submit} aria-label="Scenario">
          <div className="panel-b stack">
            <SelectField label="Fluid behaviour" value={cls} onChange={setCls}>{CLASSES.map(([k, t]) => <option key={k} value={k}>{t}</option>)}</SelectField>
            <FluidFields s={s} set={set} fluids={fluids} />
            <SurfaceFields s={s} set={set} names={names} model={model} />
            <ImpactFields s={s} set={set} support={sup} />
            <div className="field"><span className="label"><span>Temperature</span> <span className="unit">not a model input</span></span><div className="hint">Temperature acts through ρ, μ and σ. Choose Custom fluid and enter the values at your temperature.</div></div>
            <SelectField label="Model" value={model} onChange={v => setModel(v as ModelKey)} hint={MODEL_EVIDENCE[model].note}>{ALL_MODELS.map(m => <option key={m} value={m}>{MODEL_LABEL[m]}{m === 'baseline' ? ' (default)' : ''}</option>)}</SelectField>
            {errors.length > 0 && <Alert tone="warn" title="Fix these inputs first"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
            <button className="btn primary block" type="submit" disabled={!!errors.length || !!refused || pred.busy || meta.loading}>{pred.busy ? <><span className="spinner" />Running</> : 'Run scenario'}</button>
          </div>
        </form>
        <div className="stack">
          <Panel flush className="scene-panel">
            <DropScene run={runs} V={shown.V} D_mm={shown.D_mm} beta={p?.beta_max} lo={iv?.lower} hi={iv?.upper} surface={shown.surface} texture={shown.surface === 'REF-H' ? undefined : geo} bounce={close.length > 0} />
          </Panel>
          {pred.error && <ErrorBox error={pred.error} what="Scenario" />}
          {stale && <Alert tone="info">Inputs changed since this result. Run the scenario again to update it.</Alert>}
          {p && iv && asked && <Panel title="Model result" sub={`POST /api/predict · ${MODEL_LABEL[asked.model!]} on ${asked.surface}`} actions={<ReliabilityBadge p={p} />}>
            <div className={`stack${pred.busy ? ' busy' : ''}`} aria-live="polite">
              <div className="cells">
                <Stat k={<>Maximum spread β<sub>max</sub></>} v={<Num v={p.beta_max} testid="scenario-beta" />} s={`90% interval ${fmt(iv.lower, 3)} to ${fmt(iv.upper, 3)}`} />
                <Stat k="Widest diameter" v={fmt(p.beta_max * asked.D_mm, 2)} unit="mm" s="βmax × D₀" />
                <Stat k="Weber We" v={sig(p.physics.We, 3)} s="inertia over surface tension" /><Stat k="Reynolds Re" v={sig(p.physics.Re, 3)} s="inertia over viscosity" />
                <Stat k="Ohnesorge Oh" v={sig(p.physics.Oh, 3)} s="viscosity, without the speed" />
              </div>
              {!withinDomain(p) && <Alert tone="warn" title="Outside what the model has been tested on"><ul>{p.reliability.reasons.map(r => <li key={r}>{sci(r)}</li>)}</ul></Alert>}
              <div className="row between"><RunLink id={pred.runId} /><Link className="more" to="/predict">Continue in the prediction lab <Icon name="arrow" size={15} /></Link></div>
            </div>
          </Panel>}
          <div className="grid g2" style={{ alignItems: 'start' }}>
            <Panel title="Before you run" sub="Where this model applies" actions={<EvidenceBadge level={refused ? 'unavailable' : MODEL_EVIDENCE[model].level} />}>
              {route.error && <ErrorBox error={route.error} what="Applicability" onRetry={route.reload} />}{route.loading && !route.data && <Loading lines={3} />}
              {route.data && !route.data.ok && <Alert tone="bad" title="No supported model for this fluid"><p>{sci(route.data.reason)}</p><Link to="/phenomena">See what is supported</Link></Alert>}
              {route.data?.ok && <>
                <ul className="ticks">{ranges.map(([k, t, ok, r]) => <li key={k} className={ok ? 'ok' : 'warn'}><Icon name={ok ? 'ok' : 'warn'} size={15} /><span>{t}<small>tested on {r}</small></span></li>)}</ul>
                {out > 0 && <p className="small muted">{out === 1 ? 'One input is' : `${out} inputs are`} outside the measured range, so the answer will be an extrapolation.</p>}
                <details><summary>Assumptions and unsupported cases</summary><ul className="small muted"><li>Normal impact of a single drop on a dry plate.</li><li>One viscosity value: Newtonian liquids only.</li><li>No splash, breakup or receding contact line in this model.</li><li>{sci(route.data.limits)}</li></ul></details></>}
            </Panel>
            <Panel title="Closest measurements" sub="Same surface and fluid, nearest D₀ and V" actions={<Badge tone="ok">Measured</Badge>}>
              {near.loading && <Loading lines={3} />}{near.error && <ErrorBox error={near.error} what="Measurements" onRetry={near.reload} />}
              {!near.loading && !near.error && !close.length && <p className="small muted">No measured impact matches a custom fluid or surface, so recoil and rebound are not drawn.</p>}
              {close.length > 0 && Math.abs(close[0].D * 1000 / shown.D_mm - 1) > .03 && <p className="small warn-t">These drops were {fmt(close[0].D * 1000, 2)} mm, not {fmt(shown.D_mm, 2)} mm. Compare them with care.</p>}
              {close.length > 0 && <><div tabIndex={0} className="table-wrap"><table className="tbl tight"><caption className="sr-only">Closest measured impacts</caption><thead><tr>{['D₀ mm', 'V m/s', 'βmax', "Contact ms", "Rebound"].map(h => <th key={h} className="num">{h}</th>)}</tr></thead>
                <tbody>{close.map(r => <tr key={r.row_id}><td className="num">{fmt(r.D * 1000, 2)}</td><td className="num">{fmt(r.V, 2)}</td><td className="num">{fmt(r.beta, 3)}</td><td className="num">{fmt(r.tc * 1000, 1)}</td><td className="num">{pct(r.eta, 0)}</td></tr>)}</tbody></table></div>
                <p className="xs faint">Contact time is mostly scatter between repeats, and no model for it is deployed.</p><Provenance><code>/api/data</code> · Može et al. 2025</Provenance></>}
            </Panel>
          </div>
        </div>
      </div>
    </>
  );
}
