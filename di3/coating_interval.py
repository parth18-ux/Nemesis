"""U3: does a 90 % interval hold on an unseen coating or fluid when it is calibrated on whole surfaces (fluids, families) instead of
single drops? Plan and pass criterion, written before any run: experiments/u3_coating_interval/PREREG.md.

Point model: G2 (Laan with A = a + b (1 - cos theta_adv)), refitted per fold, never changed. Band: hierarchical conformal prediction
(Lee, Barber and Willett, arXiv 2306.06342), each calibration group weighs 1/(K+1) and the last 1/(K+1) sits at infinity.
Everything under 'after_the_result' was added once the result was known and decides nothing.
Run: python -m di3.coating_interval -> experiments/u3_coating_interval/summary.json"""
import json

import numpy as np
import pandas as pd

from .engine import EXP, data
from .external import panjan
from .fluid_transfer import features, load
from .transfer_interval import LEVEL, SPLITS
from .wet_transfer import Mean
from .wetting import add_theta

OUT = EXP / 'u3_coating_interval'
MIN_COV, MAX_WIDTH, SHOTS, DRAWS, SEED = .8, 1.5, (3, 5, 10), 200, 23

def hcp(groups, level=LEVEL):
    """Half-width from a list of residual arrays, one per calibration group. Second value: does it carry the finite-sample guarantee?
    Without it (fewer than 9 groups at 90 %) the largest residual is returned."""
    r = np.concatenate([np.abs(g) for g in groups]); w = np.concatenate([np.full(len(g), 1 / ((len(groups) + 1) * len(g))) for g in groups])
    i = np.argsort(r); hit = np.flatnonzero(np.cumsum(w[i]) >= level - 1e-9)
    return (float(r[i][hit[0]]), True) if len(hit) else (float(r.max()), False)

def resid(train, test):
    return np.log(test.beta.values) - Mean('laanA_th').fit(train).predict(test)[0]

def score(r, q):
    """Mean 90 % interval score on ln beta: full width plus 2 / (1 - level) times the distance outside."""
    return float(np.mean(2 * q + 2 / (1 - LEVEL) * np.maximum(np.abs(r) - q, 0)))

def split(main, key, u2, extra=None):
    """Hold out each group of `key` in turn. `u2`: half-width of the U2 band per group ('shipped' for the extra surfaces). `extra`
    rows (other surfaces, never training rows) are calibration groups too, and are held out once each against the full main model."""
    ex = {} if extra is None else {g: x for g, x in extra.groupby(key)}; rows, res = [], {}
    for g in sorted(main[key].unique()) + sorted(ex):
        te = main[main[key] == g] if g not in ex else ex[g]; tr = main[main[key] != g]; r = resid(tr, te); res[g] = r
        cal = [resid(tr[tr[key] != k], tr[tr[key] == k]) for k in sorted(tr[key].unique())]
        q0 = u2.get(g, u2['shipped']); q, ok = hcp(cal + [resid(tr, x) for k, x in ex.items() if k != g])
        rows.append({'group': g, 'extra': g in ex, 'n': len(te), 'cov': float(np.mean(np.abs(r) <= q)), 'cov_u2': float(np.mean(np.abs(r) <= q0)),
                     'half_width': q, 'half_width_u2': q0, 'guarantee': ok, 'score': score(r, q), 'score_u2': score(r, q0),
                     'offset': float(r.mean()), 'scatter': float(r.std(ddof=1))})
    t = pd.DataFrame(rows); m = t[~t.extra]; w = m.n / m.n.sum(); e = t[t.extra]
    out = {'pooled': {c: float((m[c] * w).sum()) for c in ('cov', 'cov_u2', 'score', 'score_u2')},
           'median_half_width': float(np.median(np.repeat(m.half_width, m.n))), 'worst': m.loc[m['cov'].idxmin(), ['group', 'cov']].to_dict(), 'per_group': rows}
    if len(e): out['extra_pooled'] = {'n': int(e.n.sum()), **{c: float(np.average(e[c], weights=e.n)) for c in ('cov', 'cov_u2')}}
    return out, res

def shots(res, width, rng):
    """S3: the mean residual of k drops measured on the new group corrects the offset; the rest is scored with the U2 band."""
    out = {}
    for g, r in res.items():
        out[g] = {}
        for k in SHOTS:
            cov = []
            for _ in range(DRAWS):
                p = rng.permutation(len(r)); cov.append(np.mean(np.abs(r[p[k:]] - r[p[:k]].mean()) <= width(g)))
            out[g][str(k)] = {'mean': float(np.mean(cov)), 'p10': float(np.quantile(cov, .1))}
    return out

def after(main, u2, shipped):
    """Where the misses sit, whether one odd batch decides the verdict, and drops measured per liquid and coating pair."""
    pairs = {f'{f} on {s[2:]}': resid(main[main.surface != s], x) for (f, s), x in main.groupby(['fluid', 'surface'])}
    sh = shots(pairs, lambda _: shipped, np.random.default_rng(SEED))
    odd = (main.fluid == 'water-gly60') & (main.surface == 'P:SS') & (main.D < main.D[(main.fluid == 'water-gly60') & (main.surface == 'P:SS')].mean())
    rest = main[~odd].reset_index(drop=True); keep = {}
    for s, key in SPLITS:
        v, _ = split(rest, key, u2[s]); keep[s] = {'median_half_width': v['median_half_width'], 'cov': v['pooled']['cov'], 'worst': v['worst']}
    return {'pairs': {g: {'n': len(r), 'offset': float(r.mean()), 'scatter': float(r.std(ddof=1)), 'cov_shipped': float(np.mean(np.abs(r) <= shipped))} for g, r in pairs.items()},
            'pair_shots': {'per_pair': sh, 'mean': {str(k): float(np.mean([x[str(k)]['mean'] for x in sh.values()])) for k in SHOTS}},
            'without_small_gly60_on_SS': {'dropped_rows': int(odd.sum()), 'splits': keep}}

def run():
    OUT.mkdir(parents=True, exist_ok=True); main = load(); p = features(panjan())
    ex = p[~p.surface.isin(main.surface.unique()) & p.We.between(main.We.min(), main.We.max())].reset_index(drop=True)
    tex = features(add_theta(data()[0])); tex = tex[tex.theta_src != 'surface_water_adv_fill'].reset_index(drop=True)
    U = json.loads((EXP / 'u2_transfer_interval/summary.json').read_text()); shipped = U['shipped_half_width_ln']
    u2 = {s: {x['group']: x['conformal_half_width_ln'] for x in U['splits'][s]['per_group']} | {'shipped': shipped} for s, _ in SPLITS}
    out = {'level': LEVEL, 'rows': {'main': len(main), 'extra': len(ex), 'extra_surfaces': int(ex.surface.nunique()), 'textured': len(tex),
                                    'textured_surfaces': int(tex.surface.nunique())}, 'shipped_half_width_u2': shipped, 'splits': {}, 'shots': {}}
    rng = np.random.default_rng(SEED)
    for s, key in SPLITS:
        out['splits'][s], res = split(main, key, u2[s], ex if key == 'surface' else None)
        out['shots'][s] = shots({g: r for g, r in res.items() if len(r) >= 30}, u2[s].get, rng)
    out['S1_textured_calibration'], _ = split(main, 'surface', u2['LOSO'], pd.concat([ex, tex], ignore_index=True))
    v = out['splits']; ref = pd.read_csv(EXP / 'g2_wet_transfer/predictions.csv')
    same = max(float(np.abs(np.log(main.beta.values) - ref[f'{s}_laanA_th_only_mu'].values - _oof(main, k)).max()) for s, k in SPLITS)
    out['criteria'] = {
        '1_every_group_at_least_0.80': all(x['cov'] >= MIN_COV for s in v.values() for x in s['per_group'] if not x['extra']) and v['LOSO']['extra_pooled']['cov'] >= MIN_COV,
        '2_pooled_at_least_0.90': all(s['pooled']['cov'] >= LEVEL for s in v.values()),
        '3_width_at_most_1.5_shipped': all(s['median_half_width'] <= MAX_WIDTH * shipped for s in v.values()),
        '4_score_not_worse_than_u2': all(s['pooled']['score'] <= s['pooled']['score_u2'] for s in v.values()),
        '5_point_predictions_unchanged': same < 1e-6}
    out['passed'] = all(out['criteria'].values())
    out['after_the_result'] = after(main, u2, shipped)
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); return out

def _oof(d, key):
    r = np.zeros(len(d))
    for g in d[key].unique(): k = (d[key] == g).values; r[k] = resid(d[~k], d[k])
    return r

if __name__ == '__main__':
    o = run(); print(o['rows'], o['criteria'], 'PASSED' if o['passed'] else 'NOT PASSED')
