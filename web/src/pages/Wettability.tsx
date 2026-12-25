import { useState } from 'react';
import { api } from '../api/client';
import type { DI3Prediction, FluidIn, ModelCard } from '../api/types';
import { Alert, Badge, Empty, ErrorBox, EvidenceBadge, KV, Loading, NumberField, PageHead, Panel, Provenance } from '../components/ui';
import { toSI } from '../features/fluids';
import { FluidFields, ImpactFields, impactErrors, useImpact, useReference } from '../features/impact';
import { PredictionView } from '../features/PredictionView';
import { useAction, useQuery } from '../hooks/useApi';
import { fmt, sig } from '../utils/format';

export function SupportTable({ card }: { card: ModelCard }) {
  const unit: Record<string, [number, string]> = { D: [1000, 'mm'], V: [1, 'm/s'], rho: [1, 'kg/m³'], mu: [1000, 'mPa·s'], sigma: [1000, 'mN/m'], Re: [1, ''], We: [1, ''], theta: [1, '°'] };
  return <KV rows={Object.entries(card.support).map(([k, [a, b]]) => { const [f, u] = unit[k] ?? [1, '']; return [k, `${sig(a * f, 3)} to ${sig(b * f, 3)} ${u}`] })} />;
}

export default function Wettability() {
  const { release, fluids } = useReference();
  const models = useQuery('models', sg => api.models({ signal: sg }));
  const [s, set] = useImpact();
  const [theta, setTheta] = useState(110);
  const errors = [...impactErrors({ ...s, surface: 'D200' }, 'baseline'), ...(theta > 0 && theta <= 180 ? [] : ['advancing angle must be above 0 and at most 180°'])];
  const w = useAction((signal, b: FluidIn & { theta_adv: number }) => api.wettability(b, { signal }));
  const card = models.data?.wettability;
  const submit = (e: React.FormEvent) => {
    e.preventDefault(); if (errors.length || w.busy) return;
    w.run({ D_mm: s.D_mm, V: s.V, ...toSI(s), theta_adv: theta });
  };
  const p = w.data as DI3Prediction | undefined;
  return (
    <>
      <PageHead eyebrow="Predict · separate model" title="Wettability workspace">
        A second Gaussian process, trained on Panjan et al. (2026): smooth and coated substrates from hydrophilic glass to superhydrophobic coatings.
        It corrects the Pasandideh-Fard energy balance, which takes the advancing contact angle as an input. It does not know about laser texture and
        is kept apart from the main predictor: its inputs, data and evidence are different.
      </PageHead>
      <div className="split">
        <form className="panel" onSubmit={submit} aria-label="Wettability inputs">
          <div className="panel-b stack">
            <div className="row"><EvidenceBadge level="experimental" /><Badge tone="muted" plain>POST /api/wettability/predict</Badge></div>
            <FluidFields s={s} set={set} fluids={fluids} />
            <fieldset className="fields"><legend>Substrate</legend>
              <NumberField label="Advancing contact angle θ_adv" unit="°" value={theta} onChange={setTheta} step={1} max={180}
                hint="Of water on the substrate. For other liquids the training data used the surface's water angle." />
              <input type="range" min={10} max={175} value={Number.isFinite(theta) ? theta : 110} onChange={e => setTheta(Number(e.target.value))} aria-label="Advancing contact angle slider" />
            </fieldset>
            <ImpactFields s={s} set={set} support={release?.support} />
            {errors.length > 0 && <Alert tone="warn"><ul>{errors.map(e => <li key={e}>{e}</li>)}</ul></Alert>}
            <button className="btn primary block" disabled={!!errors.length || w.busy}>{w.busy ? <><span className="spinner" />Predicting</> : 'Predict on a smooth substrate'}</button>
          </div>
        </form>
        <div className="stack">
          <Panel title="Result" sub="β_max on a smooth substrate">
            {w.error && <ErrorBox error={w.error} what="Wettability prediction" />}
            {!p && !w.busy && !w.error && <Empty>Set the contact angle and impact, then press Predict.</Empty>}
            {w.busy && !p && <Loading lines={4} />}
            {p && <div className="stack" style={{ opacity: w.busy ? .55 : 1 }}>
              <PredictionView p={p} modelKey="wettability" runId={w.runId} />
              <div className="grid g2">
                <div className="panel" style={{ boxShadow: 'none' }}><div className="panel-b">
                  <div className="stat"><div className="k">Physics part: Pasandideh-Fard energy balance</div><div className="v">{fmt(p.physics.beta_pasandideh_fard, 3)}</div>
                    <div className="s">The GP learns the log ratio between the measurement and this value.</div></div></div></div>
                <div className="panel" style={{ boxShadow: 'none' }}><div className="panel-b">
                  <div className="stat"><div className="k">Learned correction (β / β_PF)</div><div className="v">{fmt(p.beta_max / (p.physics.beta_pasandideh_fard ?? NaN), 3)}</div>
                    <div className="s">1 would mean the energy balance alone is right.</div></div></div></div>
              </div>
            </div>}
          </Panel>
          <Panel title="Model card" sub="GET /api/models → wettability">
            {models.error && <ErrorBox error={models.error} what="Model card" onRetry={models.reload} />}
            {!card && models.loading && <Loading lines={4} />}
            {card && <div className="stack">
              <KV rows={[['Name', `${card.name} · v${card.version}`], ['Role', card.role], ['Target', card.target ?? '–'], ['Training data', card.training_data ?? '–'],
                ['Interval', `${card.q_rule ?? ''}, q = ${fmt(card.q, 2)}`], ['Held-out RMSE (LOSO)', fmt((card.evidence as { loso_rmse?: number }).loso_rmse, 4)],
                ['Nominal 90% coverage (LOSO)', fmt((card.evidence as { loso_cov90_nominal?: number }).loso_cov90_nominal, 3)]]} />
              <div><h4 className="small muted">Applicable training domain</h4><SupportTable card={card} /></div>
              <Alert tone="warn" title="Limitations (from the model card)"><ul>{card.limitations.map(l => <li key={l}>{l}</li>)}</ul></Alert>
              <Provenance><code>models_v3/wettability</code> · created {card.created.slice(0, 10)} · commit <code>{card.code_commit.slice(0, 7)}</code></Provenance>
            </div>}
          </Panel>
        </div>
      </div>
    </>
  );
}
