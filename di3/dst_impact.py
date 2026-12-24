"""U1: does steady rheometry alone say which shear-thickening drops stop behaving as liquids on impact?

Data: Mobaseri, Cheng et al. PRL 2026 (doi 10.1103/fyx7-jb1d), UMN DRUM doi 10.13020/5tdy-1f17, CC0. Every number is the
authors' own value extracted from their MATLAB figures (published, not our digitisation). Cornstarch in water, D0 4.0 mm,
U0 0.5-7.2 m/s, aluminium plate.

Prediction (fixed before looking at the impact labels): a suspension whose steady flow curve shows discontinuous shear
thickening (fitted d ln mu / d ln g >= 1 above the viscosity minimum, Brown and Jaeger 2014; di3.fluids.Tabulated.dst) loses
momentum to dilatancy on impact. Observed label: the authors' dilatancy momentum fraction m_d/(m U0) > 0 (Fig. 1d colour).

The rheometry file has no fraction labels. Curves are assigned to fractions by (1) the legend marker, which matches the impact
marker for 0.431 (^), 0.411 (square), 0.392 (o), 0.364 (pentagram), 0.345 (>), and (2) viscosity order for the rest
(0.373 between 0.392 and 0.364; 0.301 lowest; one curve above 0.431 has no impact data). This assignment is inferred and is
reported as such."""
import json

import numpy as np
import pandas as pd

from . import EXP, ROOT
from .fluids import Fluid, Q, Tabulated
from .registry import support

DATA = ROOT / 'data_external' / 'mobaseri2026_shear_thickening'
OUT = EXP / 'u1_dst_impact'
REF = 'Mobaseri et al. PRL 2026, DRUM 10.13020/5tdy-1f17'
# rheometry curveID -> volume fraction (inferred, see module docstring); curves 1-6 are legend copies of 8-13
CURVE_PHI = {8: 0.431, 9: 0.411, 10: 0.392, 11: 0.373, 12: 0.364, 13: 0.345, 14: 0.301}
MARKER_PHI = {'^': 0.431, 'square': 0.411, 'o': 0.392, 'pentagram': 0.364, '>': 0.345, '*': 0.301}

def cards():
    s = pd.read_csv(DATA / 'FigS1_rheometry.csv')
    out = {}
    for cid, phi in CURVE_PHI.items():
        c = s[s.curveID == cid].sort_values(s.columns[1])
        law = Tabulated(tuple(c.iloc[:, 1]), tuple(c.viscosity), 'published', REF + ' FigS1')
        # density and surface tension are not in the data; the routing test does not use them
        out[phi] = Fluid(f'cornstarch phi {phi}', 'dense suspension', Q(None, 'kg/m3', 'unavailable', 'not in data'),
                         Q(None, 'N/m', 'unavailable', 'not in data'), law, ref=REF)
    return out

def branch_slope(law):
    """Fitted and largest single-step d ln mu / d ln g above the viscosity minimum, and the shear rate of that minimum."""
    g, mu = np.log(law.g), np.log(law.mu); k = int(np.argmin(mu))
    return float(np.polyfit(g[k:], mu[k:], 1)[0]), float((np.diff(mu[k:]) / np.diff(g[k:])).max()), float(np.exp(g[k]))

def run():
    m = pd.read_csv(DATA / 'Fig1d_momentum_fraction.csv'); m['phi'] = m.marker.map(MARKER_PHI)
    assert np.allclose(m.phi, m.iloc[:, 1], atol=1e-3), 'marker to fraction mapping disagrees with the file'
    rows, cs = [], cards()
    for phi, f in sorted(cs.items()):
        sl, step, gmin = branch_slope(f.shear); sub = m[m.phi == phi]
        obs = None if sub.empty else bool((sub['m_d/mU_0'] > 0).any())
        rows.append({'phi': phi, 'branch_slope': round(sl, 3), 'max_step_slope': round(step, 3), 'shear_rate_at_min_viscosity': round(gmin, 2), 'dst_predicted': f.shear.dst(),
                     'impacts': len(sub), 'impacts_with_dilatancy': int((sub['m_d/mU_0'] > 0).sum()), 'dilatancy_observed': obs,
                     'router_non_newtonian_impact': support(f)['non_newtonian_impact']['why_not'] or 'supported'})
    t = pd.DataFrame(rows)
    test = t[t.dilatancy_observed.notna()]
    agree_frac = int((test.dst_predicted == test.dilatancy_observed).sum())
    agree_imp = int(sum(r.impacts if r.dst_predicted == r.dilatancy_observed else 0 for r in test.itertuples()))
    # authors' observables by predicted class (their fitted values, reported, not modelled by us)
    n3 = pd.read_csv(DATA / 'Fig3a_spreading_exponent.csv'); th = pd.read_csv(DATA / 'Fig3b_sidewall_angle.csv')
    dst_phi = set(t[t.dst_predicted].phi)
    def by_class(d, col):
        d = d.assign(dst=d.marker.map(MARKER_PHI).isin(dst_phi))
        return {('dst' if k else 'no_dst'): {'n': int(len(v)), 'min': round(float(v[col].min()), 3), 'median': round(float(v[col].median()), 3),
                                              'max': round(float(v[col].max()), 3)} for k, v in d.groupby('dst')}
    s = {'fractions_tested': int(len(test)), 'fractions_correct': agree_frac, 'impacts_tested': int(test.impacts.sum()), 'impacts_correct': agree_imp,
         'criterion': 'fitted d ln mu/d ln g >= 1 above viscosity minimum (Brown and Jaeger 2014), fixed before reading impact labels',
         # sensitivity: the same threshold on the largest single step (not a fit) flags every fraction, as noise near the top
         # of each curve reaches 1; that variant would be wrong for every fraction without dilatancy
         'single_step_variant_correct': int(((test.max_step_slope >= 1) == test.dilatancy_observed).sum()),
         'slope_gap': {'max_no_dst': float(t[~t.dst_predicted].branch_slope.max()), 'min_dst': float(t[t.dst_predicted].branch_slope.min())},
         'spreading_exponent_n': by_class(n3, 'n'), 'sidewall_angle_deg': by_class(th, 'theta'),
         'mapping': 'rheometry curve to fraction inferred from legend marker and viscosity order', 'per_fraction': rows}
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / 'per_fraction.csv', index=False)
    (OUT / 'summary.json').write_text(json.dumps(s, indent=1))
    return s

if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
