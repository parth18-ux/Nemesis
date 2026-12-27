"""Deployed model specification, generated from the result files so no number is typed by hand.
Run: python -m di3.spec -> reports/MODEL_SPEC.md. Re-run after any experiment that feeds a deployed model changes."""
import json

from . import DEPLOYED, EXP, registry
from .engine import data
from .fluid_transfer import load

OUT = EXP.parent / 'reports' / 'MODEL_SPEC.md'

def _j(path): return json.loads((EXP / path).read_text())
def _f(x, n=3): return f'{x:.{n}g}'
def _rng(d, c, scale=1, n=3): return f'{_f(d[c].min() * scale, n)} to {_f(d[c].max() * scale, n)}'

def spreading():
    m, _ = data(); L = _j(f'{DEPLOYED}/summary.json'); F = _j(f'{DEPLOYED}__lofo/summary.json')['loso']; S, R = L['loso'], L.get('refh_calibrated') or {}
    worst_cov = min(S['per_surface_coverage'].items(), key=lambda kv: kv[1])
    return f"""## 1. Maximum spreading on laser-textured surfaces (deployed: `{DEPLOYED}`, level {registry.BY_KEY['spreading']['status']})

**Equation.** ln beta_max = ln[Re^(1/5) P^(1/2) / (A + P^(1/2))] + f(x), with P = We Re^(-2/5) (Laan et al. 2014 mean),
Re = rho U D0 / mu, We = rho U^2 D0 / sigma, and f a Gaussian process (Matern 3/2, heteroscedastic noise, surface random
effect) on x = (ln Re, ln We, ln D0, phi, V_tex). phi (plateau fraction) and V_tex (texture volume, um) are measured from the
surface's SEM TIFF (di3/sem_measure.py), not taken from labels.

**Inputs and units.** D0 in mm, U in m/s, rho kg/m3, sigma N/m, mu Pa s (Newtonian), SEM image or (phi, V_tex).

**Valid range (Moze et al. 2025 data, {len(m)} impacts).** We {_rng(m, 'We')}, Re {_rng(m, 'Re')}, D0 {_rng(m, 'D', 1e3)} mm,
U {_rng(m, 'V')} m/s, mu {_rng(m, 'mu', 1e3)} mPa s (water and glycerol 20 to 91 wt%), sigma {_rng(m, 'sigma', 1e3)} mN/m,
spacing {_rng(m, 'spacing')} um, depth {_rng(m, 'depth')} um.

**Accuracy (beta units).** Unseen surface (LOSO): RMSE {_f(S['rmse'])}, worst surface {S['worst_surface']} {_f(S['worst_rmse'])},
mean error {_f(S['mape_pct'], 2)} %. Unseen fluid (leave one fluid out): RMSE {_f(F['rmse'])}.
Smooth plate REF-H (outside the texture range): RMSE {_f(R.get('rmse', float('nan')))}.

**Uncertainty.** GP predictive sd; 90 % interval coverage on unseen surfaces {_f(S['coverage90'])} pooled, lowest
{worst_cov[0]} {_f(worst_cov[1])}; on unseen fluids {_f(F['coverage90'])}; REF-H after calibration {_f(R.get('coverage90', float('nan')))}.

**Refuses.** Any non-Newtonian fluid (router); conditions outside the range above are flagged as extrapolation. Accuracy drops
several fold on other labs' data (g1_fluid_transfer: Panjan to Moze).
"""

def transfer():
    d = load(); G = _j('g2_wet_transfer/summary.json'); c = G['laanA_th_constants_all_rows']; U = _j('u2_transfer_interval/summary.json')
    E = _j('u3_coating_interval/summary.json')['splits']['LOSO']['extra_pooled']
    row = lambda s: G['splits'][s]['laanA_th_only']; pub = lambda s: G['splits'][s]['laan_pub']
    cmp_ = lambda s: G['splits'][s]['compare']['laanA_th_only_vs_laan_pub']['ci95']
    worst = {s: U['splits'][s]['worst_group_conformal'] for s in U['splits']}
    lines = '\n'.join(f"| {s} | {_f(row(s)['rmse'])} | {_f(pub(s)['rmse'])} | [{_f(cmp_(s)[0], 2)}, {_f(cmp_(s)[1], 2)}] | "
                      f"{_f(U['splits'][s]['pooled_conformal_cov'])} | {worst[s]['group']} {_f(worst[s]['conformal_cov'])} |" for s in G['splits'])
    return f"""## 2. Maximum spreading of unseen Newtonian fluids on smooth or coated surfaces (`fluid_transfer`, level {registry.BY_KEY['fluid_transfer']['status']})

**Equation.** beta_max = Re^(1/5) P^(1/2) / (A + P^(1/2)), P = We Re^(-2/5), A = a + b (1 - cos theta_adv),
with a = {_f(c['a'], 4)} and b = {_f(c['b'], 4)} fitted on all Panjan rows (experiments/g2_wet_transfer). theta_adv is the advancing
angle of this liquid on this surface. Code: di3.phenomena.spreading_beta.

**Inputs and units.** D0 m, U m/s, rho kg/m3, sigma N/m, mu Pa s (rate independent: the card must be Newtonian), theta_adv deg.

**Valid range (Panjan et al. 2026, {len(d)} impacts, {d.fluid.nunique()} fluids, {d.surface.nunique()} surfaces).** We {_rng(d, 'We')},
Re {_rng(d, 'Re')}, theta_adv {_rng(d, 'theta')} deg, D0 {_rng(d, 'D', 1e3)} mm, U {_rng(d, 'V')} m/s, mu {_rng(d, 'mu', 1e3)} mPa s,
sigma {_rng(d, 'sigma', 1e3)} mN/m.

**Accuracy and uncertainty (beta units; constants refitted inside each split).** The interval is a split-conformal 90 % band on
ln beta, half-width {_f(U['shipped_half_width_ln'], 3)} (u2_transfer_interval).

| held out | RMSE | published Laan | difference 95 % CI | 90 % coverage | worst group |
|---|---|---|---|---|---|
{lines}

**Refuses.** Shear-dependent fluids; textured surfaces need the texture descriptors of model 1. The interval is valid pooled,
not per group (worst groups above are under-covered). On ten coatings it had never met (water, {E['n']} drops) it covers
{_f(E['cov_u2'])} (u3_coating_interval).
"""

def others():
    R = _j('r1_rheo_impact/summary.json'); B = R['panjan_by_theta_adv_band']; Y = _j('y1_yield_stress/summary.json')
    S = _j('b6_splash/summary.json'); C = _j('c1_coalescence/summary.json'); U1 = _j('u1_dst_impact/summary.json')
    V = _j('v2_ve_impact/summary.json')['models']['laan_pub']['offset_by_substrate']; R2 = _j('r2_pnas_rheology/summary.json')['classes']
    own = lambda c: f"{100 * R2[c]['own_lab']['inside']:.0f} % of {R2[c]['own_lab']['n']} drops inside the Newtonian 90 % band, mean ln(pred/meas) {R2[c]['own_lab']['bias']:+.3f}"
    bands = ', '.join(f"{k} RMSE {_f(v['rmse'])} (published Laan {_f(v['laan_pub_rmse'])})" for k, v in B.items())
    return f"""## 3. Shear-thinning or shear-thickening drops (`non_newtonian_impact`, level {registry.BY_KEY['non_newtonian_impact']['status']})

**Model.** Mobaseri, Kumar and Cheng 2025: viscosity at the impact's own characteristic shear rate, then their Pade approximant
(di3/rheo_impact.py, constants from the authors). Newtonian limit (Panjan, by theta_adv band): {bands}.
Below 130 deg the router flags extrapolation. Discontinuous shear thickening is refused: the rheometry rule (fitted slope of
ln mu against ln shear rate at least 1 above the viscosity minimum) matched the observed dilatant impacts in
{U1['fractions_correct']} of {U1['fractions_tested']} volume fractions and {U1['impacts_correct']} of {U1['impacts_tested']} impacts (u1_dst_impact).
On the authors' own drops, digitised (r2_pnas_rheology, criteria set before the run), neither class passes. Xanthan: {own('thinning')}, a narrow miss, and other labs miss clearly.
Cornstarch: {own('thickening')}.
Viscoelastic drops are refused: on dilute PAAm drops digitised from Avni et al. (v2_ve_impact), published Laan with the
zero-shear viscosity over-predicts by {_f(V['glass']['ve_minus_newtonian_mean_res_ln'], 2)} (glass) and
{_f(V['paper']['ve_minus_newtonian_mean_res_ln'], 2)} (paper) in ln beta beyond its error on the same lab's Newtonian drops.

## 4. Splash threshold (`splash`, level {registry.BY_KEY['splash']['status']})

Mundo-type threshold We^(1/2) Re^(1/4) = K, K = median observed {_f(S['observed_K']['median'])} (range {_f(S['observed_K']['min'])}
to {_f(S['observed_K']['max'])}) over {S['n']} Panjan thresholds. Leave one fluid out RMSE {_f(S['leave_one_fluid_out']['mundo_fit']['rmse_m_s'])} m/s
(GP {_f(S['leave_one_fluid_out']['gp']['rmse_m_s'])} m/s, not significantly better).

## 5. Coalescence neck (`coalescence`, level {registry.BY_KEY['coalescence']['status']})

Xie et al. 2025 crossover r/R0 = s/(A + s) t/t_v, s = t_v / sqrt(t_i t), t_v = mu R0/sigma, t_i = sqrt(rho R0^3/sigma),
A = {_f(C['A_fit_all_runs'])}. Leave one run out RMSE in log10(r/R0) {_f(C['mean_over_runs']['xie_A_lovo'])}. Free drops only.

## 6. Yield-stress deposition (`yield_deposition`, level {registry.BY_KEY['yield_deposition']['status']})

Jalaal 2021 Bingham thin-film scaling, nothing fitted. Final radius median ratio predicted/measured
{_f(Y['micro_L']['R']['median_ratio_pred_over_meas'])} in microgravity, {_f(Y['earth_L']['R']['median_ratio_pred_over_meas'])} in Earth gravity
(Heitmeier 2025 Carbopol). sigma {Y['assumed']['sigma_N_m']} N/m and rho {Y['assumed']['rho_kg_m3']} kg/m3 assumed. Deposition only.
"""

def run():
    head = ("# Deployed model specification\n\nGenerated by `python -m di3.spec` from the result files named in each section; "
            "no number is typed by hand. Levels: " + '; '.join(f'{k} {v}' for k, v in registry.STATUS.items()) +
            ".\nEvery model refuses fluid classes it does not cover (di3.registry.route / support).\n\n")
    OUT.write_text(head + '\n'.join([spreading(), transfer(), others()])); print(OUT)

if __name__ == '__main__':
    run()
