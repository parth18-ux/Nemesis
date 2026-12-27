import type { ModelKey, Prediction } from '../api/types';
import { intervalOf, isV21, withinDomain } from '../api/types';
import { DropScale } from '../charts/charts';
import { Alert, Badge, EvidenceBadge, KV, Num, RunLink } from '../components/ui';
import { fmt, sci, sig } from '../utils/format';
import { MODEL_EVIDENCE, MODEL_LABEL } from './fluids';

const STATUS_TEXT: Record<string, string> = {
  within_measured_support: 'Within measured support', within_validated_domain: 'Within validated domain',
  extrapolation: 'Extrapolation', outside_validated_domain: 'Outside validated domain', experimental: 'Experimental model',
};

export function ReliabilityBadge({ p }: { p: Pick<Prediction, 'reliability'> }) {
  const s = p.reliability.status;
  return <Badge tone={withinDomain(p) ? 'ok' : s === 'experimental' ? 'warn' : 'bad'}>{STATUS_TEXT[s] ?? s}</Badge>;
}

export function IntervalBar({ value, lo, hi, min, max }: { value: number; lo: number; hi: number; min: number; max: number }) {
  const X = (v: number) => `${Math.max(0, Math.min(1, (v - min) / (max - min || 1))) * 100}%`;
  return (
    <div className="interval-bar" aria-hidden="true">
      <div className="iv" style={{ left: X(lo), width: `calc(${X(hi)} - ${X(lo)})` }} />
      <div className="pt" style={{ left: X(value) }} />
    </div>
  );
}

/** Everything the API says about one prediction, nothing more. */
export function PredictionView({ p, modelKey, runId, compact, D_mm }: { p: Prediction; modelKey: ModelKey | 'wettability'; runId?: string; compact?: boolean; D_mm?: number }) {
  const iv = intervalOf(p), ev = MODEL_EVIDENCE[modelKey];
  const name = isV21(p) ? `${MODEL_LABEL[modelKey]} · v${p.model_version}` : `${p.model.name} · v${p.model.version}`;
  const ph = p.physics;
  const w = iv.upper - iv.lower, pad = Math.max(w * 1.2, p.beta_max * 0.04);
  return (
    <div className="stack" aria-live="polite">
      <div className="result-band">
        <div>
          <div className="stat"><div className="k">Predicted β<sub>max</sub> = D<sub>max</sub>/D₀</div></div>
          <div className="hero-number"><Num v={p.beta_max} testid="beta" /></div>
        </div>
        <div className="stack" style={{ gap: 8 }}>
          <div className="row between small"><span className="muted">90% prediction interval</span><span className="interval-text" data-testid="interval">{fmt(iv.lower, 3)} to {fmt(iv.upper, 3)}</span></div>
          <IntervalBar value={p.beta_max} lo={iv.lower} hi={iv.upper} min={iv.lower - pad} max={iv.upper + pad} />
          <div className="xs faint">{iv.method}{isV21(p) ? '' : ` · q = ${fmt(p.interval90.q, 2)}`}</div>
        </div>
      </div>
      {!compact && <DropScale beta={p.beta_max} lo={iv.lower} hi={iv.upper} D_mm={D_mm} />}
      <div className="row"><ReliabilityBadge p={p} />{ev && <EvidenceBadge level={ev.level} />}<Badge tone="muted" plain>{name}</Badge></div>
      {p.reliability.reasons.length > 0 && (
        <Alert tone={withinDomain(p) ? 'info' : 'warn'} title="Why the reliability check flags this">
          <ul>{p.reliability.reasons.map(r => <li key={r}>{sci(r)}</li>)}</ul>
        </Alert>
      )}
      {!compact && (
        <div className="grid g2">
          <div>
            <h4 className="small muted" style={{ marginBottom: 6 }}>Dimensionless groups</h4>
            <KV rows={[['Reynolds Re', sig(ph.Re, 4)], ['Weber We', sig(ph.We, 4)], ['Ohnesorge Oh', sig(ph.Oh, 3)],
              ...(ph.Ca !== undefined ? [['Capillary Ca', sig(ph.Ca, 3)] as [string, string]] : []),
              ...(ph.P !== undefined ? [['Impact number P = We·Re^−0.4', sig(ph.P, 3)] as [string, string]] : [])]} />
          </div>
          <div>
            <h4 className="small muted" style={{ marginBottom: 6 }}>Surface descriptors</h4>
            {isV21(p)
              ? <KV rows={[['Plateau fraction φ', sig(ph.phi, 3)], ['Texture volume', `${sig(ph.texvol, 3)} µm`], ['Provenance', 'v2.1 geometry (track width × spacing)']]} />
              : p.descriptors.phi === undefined ? <KV rows={[['Advancing angle θadv', `${sig(p.descriptors.theta_adv as number, 3)}°`], ['Texture', 'none: smooth substrate']]} />
              : <KV rows={[['Plateau fraction φ', sig(p.descriptors.phi as number, 3)], ['Depth', `${sig(p.descriptors.depth_um as number, 3)} µm`], ['Provenance', String(p.descriptors.source ?? '–')]]} />}
            {isV21(p) && <div className="xs faint" style={{ marginTop: 6 }}>Feature-space distance percentile {fmt(p.reliability.ood_percentile, 1)}</div>}
            {!isV21(p) && p.reliability.sd_percentile !== undefined && <div className="xs faint" style={{ marginTop: 6 }}>Reliability model SD percentile {fmt(p.reliability.sd_percentile, 1)} (of held-out textured surfaces)</div>}
          </div>
        </div>
      )}
      {ev && !compact && <p className="xs faint" style={{ margin: 0 }}>{ev.note}</p>}
      <RunLink id={runId} />
    </div>
  );
}
