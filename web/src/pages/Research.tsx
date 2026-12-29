import { useMemo, type ReactNode } from 'react';
import { Link, useSearchParams } from 'react-router';
import { api } from '../api/client';
import { Bars, IntervalRows } from '../charts/charts';
import { Tex } from '../components/Tex';
import { Alert, Badge, ErrorBox, EvidenceBadge, levelFromStatus, Loading, PageHead, Panel, Provenance, Stat, Tabs } from '../components/ui';
import { useQuery } from '../hooks/useApi';
import { fmt, pct, sci, sig } from '../utils/format';

type Tab = 'methods' | 'evidence' | 'studies';
/* eslint-disable @typescript-eslint/no-explicit-any -- result files have one shape each, read only through R below */
function R({ name, children }: { name: string; children: (d: any) => ReactNode }) {
  const q = useQuery<any>(`result:${name}`, s => api.result(name, { signal: s }));
  if (q.error) return <ErrorBox error={q.error} what={`Result file ${name}`} onRetry={q.reload} />;
  if (!q.data) return <Loading label={`Loading ${name}`} lines={3} />;
  return <>{children(q.data)}<div style={{ marginTop: 12 }}><Provenance><code>/api/results/{name}</code></Provenance></div></>;
}

export default function Research() {
  const [q, setQ] = useSearchParams();
  const tab = (['methods', 'evidence', 'studies'].includes(q.get('tab') ?? '') ? q.get('tab') : 'evidence') as Tab;
  return (
    <>
      <PageHead eyebrow="Data and evidence" title="Research centre">
        What was tested, how, and where it fails. Every number is read from a result file on the server when the page opens.
      </PageHead>
      <Tabs label="Research sections" value={tab} onChange={t => setQ({ tab: t }, { replace: true })} options={[['evidence', 'Model evidence'], ['studies', 'Studies'], ['methods', 'Methodology']]} />
      {tab === 'evidence' && <Evidence />}{tab === 'studies' && <Studies />}{tab === 'methods' && <Methods />}
    </>
  );
}

interface SiteStats { zoo: { name: string; loso: number; refh: number }[]; by_fluid: { gly: number; loso_cov: number; refh_cov: number }[] }

function Evidence() {
  const stats = useQuery('stats', async signal => ({ data: await fetch('/stats.json', { signal }).then(r => { if (!r.ok) throw Error('stats.json missing'); return r.json() as Promise<SiteStats> }) }));
  const models = useQuery('models', s => api.models({ signal: s }));
  const gly = (g: number) => g ? `${g} wt% glycerol` : 'Water';
  const zoo = useMemo(() => [...(stats.data?.zoo ?? [])].sort((a, b) => a.loso - b.loso), [stats.data]);
  const u = models.data?.unified.evidence as any, rel = models.data?.reliability.evidence as any;
  return (
    <div className="stack">
      <div className="grid g2" style={{ alignItems: 'start' }}>
        <Panel title={zoo.length ? `${zoo.length} learners on the same inputs` : 'Learners on the same inputs'} sub="RMSE on held-out surfaces, β units. Lower is better.">
          {stats.error && <ErrorBox error={stats.error} what="Learner comparison" />}{stats.loading && <Loading lines={6} />}
          {zoo.length > 0 && <><Bars ariaLabel="Held-out RMSE by learner" rows={zoo.map((z, i) => ({ label: z.name, value: z.loso, highlight: i === 0 }))} format={v => fmt(v, 4)} />
            <Provenance><code>stats.json</code> built with the v2.1 release</Provenance></>}
        </Panel>
        <Panel title="Release candidates" sub="Change in RMSE against the baseline, 95% paired surface bootstrap">
          <R name="benchmark">{d => <>
            <IntervalRows ariaLabel="RMSE change against baseline with 95% intervals" xLabel="Δ RMSE (left of zero is better)" refLine={{ x: 0, label: 'baseline' }}
              rows={d.metrics.filter((m: any) => m.model !== 'baseline').map((m: any) => { const b = d.metrics.find((x: any) => x.model === 'baseline'); return { label: m.label, value: m.loso_rmse - b.loso_rmse, lo: m.delta_vs_baseline_ci95[0], hi: m.delta_vs_baseline_ci95[1], note: fmt(m.loso_rmse, 4) } })} />
            <p className="small muted" style={{ marginTop: 12 }}>{d.selection_rule} {d.selection_limitation}</p></>}</R>
        </Panel>
      </div>
      <Panel title="Where the interval holds, and where it does not" sub="Share of impacts inside the 90% interval. The dashed line marks 90%.">
        {stats.data && <div className="grid g2">
          <div><h3 className="small">Unseen textured surfaces</h3><Bars ariaLabel="Coverage on textured surfaces by fluid" max={1} target={0.9} rows={stats.data.by_fluid.map(f => ({ label: gly(f.gly), value: f.loso_cov, highlight: true }))} format={v => pct(v, 0)} /></div>
          <div><h3 className="small">Smooth plate REF-H</h3><Bars ariaLabel="Coverage on the smooth plate by fluid" max={1} target={0.9} rows={stats.data.by_fluid.map(f => ({ label: gly(f.gly), value: f.refh_cov, tone: 'var(--warn)' }))} format={v => pct(v, 0)} /></div>
        </div>}
        <p className="small muted" style={{ marginTop: 12 }}>The smooth plate is hydrophobic, the textured surfaces are superhydrophobic, and wettability is not an input to the baseline.</p>
      </Panel>
      <div className="grid g2" style={{ alignItems: 'start' }}>
        <Panel title="Nested selection check" sub="The selection procedure itself, scored on surfaces it never saw">
          <R name="nested">{d => <><div className="grid g3"><Stat k="Nested RMSE" v={fmt(d.nested_rmse, 4)} /><Stat k="Baseline RMSE" v={fmt(d.baseline_rmse, 4)} /><Stat k="90% coverage" v={pct(d.coverage, 1)} /></div>
            <Bars ariaLabel="Nested coverage by held-out surface" max={1} target={0.9} rows={d.folds.map((f: any) => ({ label: f.outer, value: f.coverage, highlight: f.coverage >= 0.9 }))} format={v => pct(v, 0)} />
            <p className="small muted">{d.limitation}</p></>}</R>
        </Panel>
        <Panel title="DI3 unified model" sub="Laan mean plus Gaussian process">
          {models.error && <ErrorBox error={models.error} what="Model cards" />}{!u && models.loading && <Loading lines={4} />}
          {u && <div className="stack"><div className="grid g3"><Stat k="RMSE, unseen surface" v={fmt(u.loso.rmse, 4)} /><Stat k="Worst surface" v={fmt(u.loso.worst_rmse, 4)} s={u.loso.worst_surface} /><Stat k="90% coverage" v={pct(u.loso.coverage90, 1)} s="on held-out surfaces" /></div>
            <Alert tone="warn" title="Limitations from the model card"><ul>{models.data!.unified.limitations.map(l => <li key={l}>{sci(l)}</li>)}</ul></Alert>
            {rel?.ood && <p className="small muted" style={{ margin: 0 }}>The reliability model separates the smooth plate from textured surfaces with AUROC {fmt(rel.ood.refh_vs_textured_auroc.gp_sd, 2)}. It cannot tell which single impacts will miss (AUROC {fmt(rel.ood.miss_detection_auroc.gp_sd, 2)}, where 0.5 is chance).</p>}
            <Provenance><code>/api/models</code></Provenance></div>}
        </Panel>
      </div>
    </div>
  );
}

function Study({ title, k, children }: { title: string; k: string; children: ReactNode }) {
  const reg = useQuery('phenomena', s => api.phenomena({ signal: s }));
  const p = reg.data?.phenomena.find(x => x.key === k);
  return <Panel title={title} actions={p && <EvidenceBadge level={levelFromStatus(p.status, k === 'cfd')} />}>{children}</Panel>;
}

const ci = (a: number[]) => `95% interval ${sig(a[0], 2)} to ${sig(a[1], 2)}`;

function Studies() {
  return (
    <div className="grid g2" style={{ alignItems: 'start' }}>
      <Study title="Unseen fluids" k="fluid_transfer"><R name="g2_wet_transfer">{d => <>
        <p className="small muted">Laan's formula with a constant that depends on the advancing angle, two fitted numbers, tested by leaving out whole fluid families.</p>
        <Bars ariaLabel="RMSE on unseen fluid families" rows={[['laanA_th_only', 'Laan with contact angle'], ['laan_pub', 'Published Laan'], ['pf_only', 'Energy balance']].map(([m, l], i) => ({ label: l, value: d.splits.LOFFO[m].rmse, highlight: !i }))} format={v => fmt(v, 3)} />
        <p className="xs faint">RMSE in β units on {d.splits.LOFFO.laanA_th_only.n} impacts (Panjan et al.).</p></>}</R></Study>
      <Study title="Which fluid was it?" k="inverse"><R name="b5_inverse">{d => <>
        <p className="small muted">Given the measured spread on a surface the model never saw, name the fluid out of five.</p>
        <div className="grid g3"><Stat k="Named correctly" v={pct(d.beta.accuracy, 0)} s={ci(d.beta.acc_ci95_surface_bootstrap)} /><Stat k="Laan formula alone" v={pct(d.beta_laan.accuracy, 0)} s="same drops" /><Stat k="Chance" v={pct(d.chance, 0)} /></div>
        <p className="xs faint" style={{ marginTop: 8 }}>Uses the DI3 unified model, with the spread as the only observation. {pct(d.beta.within_one_class, 1)} are the right fluid or its neighbour.</p></>}</R></Study>
      <Study title="Splash speed" k="splash"><R name="b6_splash">{d => <>
        <p className="small muted">Error in the splash threshold speed for liquids left out of the fit, {d.n} thresholds.</p>
        <Bars ariaLabel="Splash speed error by model" rows={[['gp', 'Gaussian process'], ['mundo_fit', 'Mundo, refitted'], ['ridge', 'Ridge'], ['mundo_pub', 'Mundo, published']].map(([m, l], i) => ({ label: l, value: d.leave_one_fluid_out[m].rmse_m_s, highlight: !i }))} format={v => `${fmt(v, 2)} m/s`} />
        <p className="small muted">GP against refitted Mundo: {ci(d.leave_one_fluid_out.best_vs_mundo_fit_ci)} m/s{d.leave_one_fluid_out.best_vs_mundo_fit_ci[1] > 0 ? '. It includes zero, so the gain is not significant.' : '.'}</p></>}</R></Study>
      <Study title="Coalescence" k="coalescence"><R name="c3_coalescence_cross">{d => <>
        <p className="small muted">The neck growth law fitted on Xie et al., tried without refitting on sessile drops from another laboratory.</p>
        <div className="grid g2"><Stat k="Error in its own dataset" v={fmt(d.xie_in_dataset_reference.xie_A071, 3)} s="log₁₀ RMSE" /><Stat k="Range on the other lab" v={`${fmt(Math.min(...d.runs.map((r: any) => r.log10_rmse_nominal)), 2)} to ${fmt(Math.max(...d.runs.map((r: any) => r.log10_rmse_nominal)), 2)}`} s={`log₁₀ RMSE over ${d.runs.length} runs`} /></div>
        <p className="small muted" style={{ marginTop: 8 }}>The law does not transfer without a refit.</p></>}</R></Study>
      <Study title="Viscoelastic drops" k="viscoelastic"><R name="v2_ve_impact">{d => { const o = d.models.laan_pub.offset_by_substrate; return <>
        <p className="small muted">Published Laan on {d.n_ve} viscoelastic impacts digitised from Avni et al. The numbers are the over-prediction beyond the same laboratory's Newtonian drops.</p>
        <div className="grid g2">{Object.keys(o).map(s => <Stat key={s} k={`On ${s}`} v={pct(Math.exp(o[s].ve_minus_newtonian_mean_res_ln) - 1, 0)} s={`${ci(o[s].ci95)} in ln β`} />)}</div>
        <p className="small muted" style={{ marginTop: 8 }}>Impact spreading of viscoelastic fluids is therefore refused.</p></> }}</R></Study>
      <Study title="Shear-thinning drops" k="non_newtonian_impact"><R name="x1_xanthan_impact">{d => <>
        <p className="small muted">A published shear-thinning model on {d.n} xanthan impacts digitised from Biroun et al., nothing refitted.</p>
        <div className="grid g2"><Stat k="Mean over-prediction" v={fmt(d.models.r1.all.bias, 2)} s="β units" /><Stat k="Water, same laboratory" v={fmt(d.water_control_1p4_m_s.r1 - d.water_control_1p4_m_s.measured_fig4b, 2)} s="β units, control" /></div>
        <p className="small muted" style={{ marginTop: 8 }}>Shear-thinning spreading is not supported by this evidence.</p></>}</R></Study>
      <Study title="Yield-stress deposits" k="yield_deposition"><R name="y1_yield_stress">{d => <>
        <p className="small muted">Jalaal's thin-film scaling on Carbopol deposits. A ratio of 1 is a perfect prediction of the final radius.</p>
        <div className="grid g2"><Stat k="Earth gravity" v={fmt(d.earth_L.R.median_ratio_pred_over_meas, 2)} s="median predicted / measured" /><Stat k="Microgravity" v={fmt(d.micro_L.R.median_ratio_pred_over_meas, 2)} s="median predicted / measured" /></div>
        <p className="small muted" style={{ marginTop: 8 }}>Deposition only, not impact. Surface tension and density were assumed.</p></>}</R></Study>
      <Study title="CFD against experiments" k="cfd"><R name="v1_cfd_validation">{d => <>
        <p className="small muted">{d.cases} simulated impacts compared with Panjan et al. measurements, nothing fitted.</p>
        <Bars ariaLabel="CFD error against simple models" rows={[{ label: 'Basilisk CFD', value: d.cfd.rmse, tone: 'var(--sim)' }, { label: 'Published Laan', value: d.laan_pub_same_rows.rmse }, { label: 'Laan with contact angle', value: d.laanA_th_LOFO_same_rows.rmse, highlight: true }]} format={v => fmt(v, 3)} />
        <p className="xs faint">RMSE in β units on the same impacts. The simulation is less accurate than the two-constant formula here.</p></>}</R></Study>
      <Study title="CFD with a moving contact line" k="cfd"><R name="v4_cfd_wetting">{d => <>
        <p className="small muted">{d.test.new.n} impacts on wetting surfaces that the simulation had never been run on, pass limits set first. No constant is fitted to a spreading factor.</p>
        <Bars ariaLabel="CFD error before and after the moving contact line" rows={[{ label: 'First version', value: d.test.old.rmse }, { label: 'Main liquid body only', value: d.test.old_main_body.rmse }, { label: 'And a moving contact line', value: d.test.new.rmse, tone: 'var(--sim)' }]} format={v => fmt(v, 3)} />
        <p className="xs faint">RMSE in β units. The mean error falls from {fmt(d.test.old.mape_pct, 1)} % to {fmt(d.test.new.mape_pct, 1)} %. Largest miss: water on glass, {fmt(d.test.new_by_pair['water P:Glass'].mape_pct, 0)} %.</p></>}</R></Study>
    </div>
  );
}

function Methods() {
  const reg = useQuery('phenomena', s => api.phenomena({ signal: s }));
  const lim = (k: string) => { const t = reg.data?.phenomena.find(p => p.key === k)?.limits; return t && sci(t) };
  const S: [string, string, ReactNode][] = [
    ['physics', 'Physics of droplet impact', <><p>A falling drop carries kinetic energy. On impact it spreads into a thin sheet until viscosity has dissipated that energy or surface tension has stored it, and then it recoils. The widest point, divided by the initial diameter, is the maximum spreading ratio.</p><Tex label="beta max equals D max over D zero">{'\\beta_{max} = \\frac{D_{max}}{D_0}'}</Tex></>],
    ['groups', 'Dimensionless quantities', <><p>Re compares inertia with viscosity, We compares inertia with surface tension, and Oh combines the two without the speed.</p><Tex label="Reynolds, Weber and Ohnesorge numbers">{'Re = \\frac{\\rho V D_0}{\\mu}, \\qquad We = \\frac{\\rho V^2 D_0}{\\sigma}, \\qquad Oh = \\frac{\\sqrt{We}}{Re}'}</Tex><p>Laan et al. (2014) join the viscous and capillary limits with one impact number P and one constant A.</p><Tex label="Laan spreading formula">{'\\beta_{max} = Re^{1/5}\\,\\frac{P^{1/2}}{A + P^{1/2}}, \\qquad P = We\\,Re^{-2/5}'}</Tex></>],
    ['sem', 'Surface morphology and SEM', <><p>The surfaces are grids of laser tracks. Two numbers describe them: the plateau fraction φ, which is the share left flat, and the texture volume per area, which is the removed share times the depth.</p><Tex label="Texture volume">{'V_{tex} = (1 - \\varphi)\\, h'}</Tex><p>φ is measured from the image by thresholding the local horizontal gradient over nine settings. The spread between settings is reported as its uncertainty. The threshold was fixed on one microscope. <Link to="/sem">Open the SEM lab</Link></p></>],
    ['gp', 'Gaussian process', <><p>A Gaussian process predicts from similarity to measured impacts, and its uncertainty grows away from them. The baseline works on ln β with a Matérn 3/2 kernel over five inputs.</p><Tex label="Matern three halves kernel">{'k(x,x\') = s^2\\left(1+\\sqrt{3}\\,r\\right)e^{-\\sqrt{3}\\,r}, \\qquad x = (\\ln Re,\\ \\ln We,\\ \\ln D_0,\\ \\varphi,\\ V_{tex})'}</Tex></>],
    ['selection', 'Architecture and selection', <><p>The DI3 model adds the Gaussian process to the Laan formula, so it learns only what the physics misses.</p><Tex label="Unified model">{'\\ln \\beta_{max} = \\ln \\beta_{Laan}(Re, We; A) + f(x)'}</Tex><p>A candidate replaces the baseline only if its improvement on held-out surfaces has a 95% bootstrap interval that excludes zero. None of the v2.1 candidates passed, so the simplest model stayed.</p></>],
    ['uncertainty', 'Calibration and uncertainty', <><p>The interval multiplies the model's standard deviation by a factor q, chosen so that 90% of held-out errors fall inside.</p><Tex label="Prediction interval">{'\\left[\\, e^{\\mu - q\\sigma},\\ e^{\\mu + q\\sigma} \\,\\right]'}</Tex><p>The DI3 model has one q per fluid family. Calibration holds on average over surfaces like the training ones. It is not a guarantee for a new kind of surface.</p></>],
    ['generalisation', 'Generalising to new surfaces and fluids', <><p>Random splits would let the model see near copies of its test points. Here a whole surface, or a whole fluid, is left out each time. The smooth plate REF-H is kept out of all fitting as a stress test.</p>{lim('fluid_transfer') && <p>{lim('fluid_transfer')}</p>}</>],
    ['wettability', 'Wettability', <><p>A separate model corrects the Pasandideh-Fard energy balance, which includes the advancing contact angle.</p><Tex label="Pasandideh-Fard energy balance">{'\\beta_{PF} = \\sqrt{\\frac{We + 12}{3(1-\\cos\\theta_{adv}) + 4\\,We/\\sqrt{Re}}}'}</Tex>{lim('wettability') && <p>{lim('wettability')}</p>}</>],
    ['nonnewtonian', 'Non-Newtonian and viscoelastic fluids', <>{lim('non_newtonian_impact') && <p>{lim('non_newtonian_impact')}</p>}{lim('viscoelastic') && <p>{lim('viscoelastic')}</p>}</>],
    ['other', 'Coalescence, splash and yield stress', <>{['coalescence', 'splash', 'yield_deposition'].map(k => lim(k) && <p key={k}><strong>{reg.data!.phenomena.find(p => p.key === k)!.label}.</strong> {lim(k)}</p>)}</>],
    ['cfd', 'CFD', <><p>Basilisk solves the axisymmetric two-phase Navier-Stokes equations with a volume of fluid interface on an adaptive grid. The wall is smooth, and the contact angle is either fixed or follows the Cox-Voinov law.</p>{lim('cfd') && <p>{lim('cfd')}</p>}<p><Link to="/cfd">Open the CFD workspace</Link></p></>],
    ['limits', 'Limitations and next steps', <><p>The main evidence comes from one laboratory's laser textured aluminium with water and glycerol. An independent laboratory test on textured surfaces is still missing. {lim('spreading')}</p><p>The most useful next measurements are new spacings, which the <Link to="/design?tab=recommend">experiment recommender</Link> ranks, and impacts of non-Newtonian drops with full rheometry.</p></>],
  ];
  return (
    <div className="method">
      <nav aria-label="Methodology contents" className="toc">{S.map(([id, t], i) => <a key={id} href={`#${id}`} onClick={e => { e.preventDefault(); document.getElementById(id)?.scrollIntoView() }}><span className="mono xs">{i + 1}</span>{t}</a>)}</nav>
      <article className="prose">{reg.error && <ErrorBox error={reg.error} what="Research registry" />}{S.map(([id, t, body]) => <section key={id} id={id}><h2>{t}</h2>{body}</section>)}
        <p className="xs"><Badge tone="muted" plain>Sources</Badge> Data: Može et al. 2025, Panjan et al. 2026. Limits on this page are quoted from the research registry.</p></article>
    </div>
  );
}
