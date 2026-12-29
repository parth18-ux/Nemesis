"""Read-only evidence for the validation page and the research dashboard. Every metric is recomputed here from the saved
held-out predictions; nothing is typed in and no model is run."""
import hashlib
import json
from functools import lru_cache
from typing import Literal

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException

from .. import DEPLOYED, EXP, ROOT, V21, __version__, registry

router = APIRouter()
STATUS = ROOT / 'di3/api/status'
Z90, DRAWS, SEED = 1.6448536, 4000, 23
MOZE = 'moze2025'

SPLITS = {
    'loso': {'label': 'Unseen surface', 'short': 'LOSO', 'group': 'surface', 'dataset': MOZE,
             'definition': 'Each textured surface is removed in turn, the model is fitted on the other eleven, and it predicts the one it has not seen.',
             'train': '11 of 12 textured surfaces', 'test': 'the 12th surface, each in turn',
             'limits': ['All surfaces come from one laboratory and one laser texturing method.', 'Rows of the same condition are replicates, so the number of independent conditions is smaller than n.']},
    'lofo': {'label': 'Unseen fluid', 'short': 'LOFO', 'group': 'fluid', 'dataset': MOZE,
             'definition': 'Each of the five water and glycerol mixtures is removed in turn and predicted from the other four.',
             'train': '4 of 5 fluids on all textured surfaces', 'test': 'the 5th fluid, each in turn',
             'limits': ['Five fluids give only five groups, so the confidence interval is rough.', 'All five are Newtonian mixtures of the same two liquids.']},
    'losfo': {'label': 'Unseen surface and fluid', 'short': 'LOSFO', 'group': 'surface', 'dataset': MOZE,
              'definition': 'Each surface and fluid pair is predicted from rows that contain neither that surface nor that fluid.',
              'train': '11 surfaces and 4 fluids', 'test': 'the one missing surface with the one missing fluid, 60 pairs',
              'limits': ['The hardest test on this dataset, but still one laboratory.', 'The interval resamples surfaces only, not fluids.']},
    'refh': {'label': 'Smooth plate', 'short': 'REF-H', 'group': 'fluid', 'dataset': MOZE,
             'definition': 'The model is fitted on all textured surfaces and predicts the smooth hydrophobic plate, which was kept out of every fit and choice.',
             'train': 'all 12 textured surfaces', 'test': 'the smooth plate REF-H',
             'limits': ['One surface only.', 'Wettability is not an input to these models, and the plate wets differently from the textures.']},
    'external': {'label': 'Other datasets', 'short': 'External', 'group': 'surface', 'dataset': 'panjan2026',
                 'definition': 'Models compared with impacts from other publications. Each entry says what, if anything, was fitted.',
                 'train': 'see the model note', 'test': 'the whole external dataset',
                 'limits': ['Panjan et al. work in the same laboratory as the training data, so that set tests new fluids and coatings, not a new laboratory.',
                            'The Avni and Biroun values were digitised by us from published figures.', 'No independent laboratory has tested the textured surface model.']},
}
LABEL = {'baseline': 'Baseline GP (v2.1, default)', 'matern52': 'Matérn 5/2 GP (v2.1)', 'structured': 'Structured GP (v2.1)', 'physics_residual': 'Physics residual GP (v2.1)',
         DEPLOYED: 'Unified + Laan GP (DI3)', 'v21_baseline_refit': 'Baseline GP, refitted per split', 'p3_laan': 'Laan mean + GP', 'p5_unified': 'Unified GP without Laan',
         'ref_xgboost': 'XGBoost', 'b1_rf': 'Random forest', 'b1_ridge': 'Ridge regression', 'b1_laan_pub': 'Laan formula, published', 'b1_laan_fit': 'Laan formula, refitted',
         'b1_jereb_beta': 'Jereb et al. correlation', 'b1_mean': 'Constant mean'}
V21_MODELS = ('baseline', 'matern52', 'structured', 'physics_residual')
REFIT = {'baseline': 'v21_baseline_refit', 'physics_residual': 'p3_laan'}  # the same models refitted by the DI3 engine, same numbers
SHOWN = (DEPLOYED, 'v21_baseline_refit', 'p3_laan', 'p5_unified', 'ref_xgboost', 'b1_rf', 'b1_ridge', 'b1_jereb_beta', 'b1_laan_pub', 'b1_laan_fit', 'b1_mean')
EXTERNAL = {
    'g2': ('Laan with contact angle, unseen fluid family', 'panjan2026', 'Two constants fitted on the other fluid families of Panjan et al.', 'g2_wet_transfer'),
    'laan': ('Published Laan formula on Panjan et al.', 'panjan2026', 'Nothing fitted. The spread used for the interval comes from the other fluid families.', 'g2_wet_transfer'),
    'cfd': ('Basilisk simulation, fixed wall angle (first version)', 'panjan2026', 'Simulation, nothing fitted. One prediction per condition, no interval.', 'v1_cfd_validation'),
    'cfd_wetting': ('Basilisk simulation, moving contact line, wetting surfaces', 'panjan2026',
                    'Simulation, no constant fitted to a spreading factor. Impacts it had never been run on; no interval.', 'v4_cfd_wetting'),
    'avni': ('Published Laan formula on viscoelastic drops', 'avni2026', 'Nothing fitted. Zero-shear viscosity used. Shown because it fails: these fluids are refused by the platform.', 'v2_ve_impact'),
    'biroun': ('Shear-thinning model on xanthan drops', 'biroun2023', 'Published model, nothing refitted. Shown because it fails: these fluids are refused by the platform.', 'x1_xanthan_impact'),
}
FLUID = {0: 'Water', 20: '20 wt% glycerol', 60: '60 wt% glycerol', 78: '78 wt% glycerol', 91: '91 wt% glycerol'}


def _models(split):
    if split == 'external': return {k: v[0] for k, v in EXTERNAL.items()}
    tag, need = {'loso': ('', 'loso'), 'refh': ('', 'refh'), 'lofo': ('__lofo', 'loso'), 'losfo': ('__losfo', 'loso')}[split]
    names = [m for m in SHOWN if (EXP / f'{m}{tag}/{need}_predictions.csv').exists() and (EXP / f'{m}{tag}/summary.json').exists()]
    if not tag: names = list(V21_MODELS) + [m for m in names if m not in ('v21_baseline_refit', 'p3_laan')]  # the same fits as baseline and physics_residual
    return {m: LABEL[m] for m in names}


def _load(split, model):
    """One frame with y, p, sd (log, NaN if the model gives none), surface, fluid; plus the file it came from."""
    if split == 'external':
        name = EXTERNAL[model][3]; f = EXP / name / {'cfd': 'runs.csv', 'cfd_wetting': 'test_runs.csv'}.get(model, 'predictions.csv'); d = pd.read_csv(f); sd = np.nan
        if model in ('g2', 'laan'):
            c = 'LOFFO_laanA_th_only' if model == 'g2' else 'LOFFO_laan_pub'; p, sd = np.exp(d[c + '_mu']), d[c + '_sd']
        elif model == 'cfd': p = d.beta_cfd
        elif model == 'cfd_wetting': d = d[d.new].reset_index(drop=True); p = d.beta_body
        elif model == 'biroun': p, d['surface'] = d.r1, 'Superhydrophobic coating'
        else:
            q = np.sqrt(d.We * d.Re ** -.4); p, d['surface'] = d.Re ** .2 * q / (1.24 + q), d.substrate  # Laan et al. 2014
        out = pd.DataFrame({'y': d.beta, 'p': p, 'sd': sd, 'surface': d.surface.str.removeprefix('P:'), 'fluid': d.fluid})
        return out, f, json.loads((EXP / name / 'summary.json').read_text()) if (EXP / name / 'summary.json').exists() else {}, name
    kind = 'refh' if split == 'refh' else 'loso'
    if model in V21_MODELS:
        f = V21 / f'results/{kind}_predictions.csv'; d = pd.read_csv(f); d = d[d.model == model].reset_index(drop=True)
        gly = d.condition.str.split('|').str[1].astype(int)
        return pd.DataFrame({'y': d.beta, 'p': d.prediction, 'sd': d.sd_log, 'surface': d.surface, 'fluid': gly.map(FLUID)}), f, {}, model
    name = model + {'lofo': '__lofo', 'losfo': '__losfo'}.get(split, ''); f = EXP / name / f'{kind}_predictions.csv'; d = pd.read_csv(f)
    out = pd.DataFrame({'y': d.beta, 'p': np.exp(d.mu), 'sd': d.sd, 'surface': d.surface if 'surface' in d else 'REF-H', 'fluid': d.gly.map(FLUID)})
    return out, f, json.loads((EXP / name / 'summary.json').read_text()), name


def metrics(d):
    e = d.p - d.y; ss = float(((d.y - d.y.mean()) ** 2).sum())
    cov = None if d.sd.isna().any() else float((np.abs(np.log(d.y) - np.log(d.p)) <= Z90 * d.sd).mean())
    return {'n': len(d), 'rmse': float(np.sqrt((e ** 2).mean())), 'mae': float(e.abs().mean()), 'bias': float(e.mean()),
            'r2': 1 - float((e ** 2).sum()) / ss if ss else None, 'coverage90': cov}


def group_ci(d, group):
    """95 % interval that resamples whole groups, because rows inside a surface or fluid are not independent."""
    e = d.p - d.y; g = pd.DataFrame({'g': d[group], 'se': e ** 2, 'ae': e.abs(), 'e': e, 'n': 1.}).groupby('g').sum().to_numpy()
    if len(g) < 3: return None
    s = g[np.random.default_rng(SEED).integers(0, len(g), (DRAWS, len(g)))].sum(1); q = lambda v: [float(x) for x in np.percentile(v, [2.5, 97.5])]
    return {'rmse': q(np.sqrt(s[:, 0] / s[:, 3])), 'mae': q(s[:, 1] / s[:, 3]), 'bias': q(s[:, 2] / s[:, 3]), 'groups': len(g), 'unit': group, 'draws': DRAWS, 'seed': SEED}


def commits():
    f = STATUS / 'commits.json'; return json.loads(f.read_text()) if f.exists() else {}


@lru_cache(maxsize=64)
def _validation(split, model):
    S = SPLITS[split]; d, f, summ, name = _load(split, model); rel = str(f.relative_to(ROOT)); by = 'fluid' if split == 'refh' or model in ('avni', 'biroun') else S['group']
    other = 'fluid' if by == 'surface' else 'surface'; ext = EXTERNAL.get(model) if split == 'external' else None; key = ext[1] if ext else S['dataset']; e = d.p - d.y
    worst = d.assign(e=e).reindex(e.abs().sort_values(ascending=False).index[:8])
    grp = lambda c: [{'group': str(k)} | metrics(v) for k, v in d.groupby(c, sort=False)]
    run = ('python -m di3.run ' + name) if summ.get('spec') else {'g2_wet_transfer': 'python -m di3.wet_transfer', 'v2_ve_impact': 'python -m di3.ve_impact', 'x1_xanthan_impact': 'python -m di3.xanthan_impact',
                                                                      'v1_cfd_validation': 'python -m di3.cfd_validate',
                                                                      'v4_cfd_wetting': 'python -m di3.cfd_wetting test'}.get(name)
    ds = registry.DATASETS[key]
    return {'split': split, 'model': model, 'model_label': (ext[0] if ext else LABEL[model]), 'metrics': metrics(d), 'ci95': group_ci(d, by), 'group_by': by,
            'groups': {by: grp(by), other: grp(other)}, 'worst': [{'surface': r.surface, 'fluid': r.fluid, 'measured': r.y, 'predicted': r.p, 'error': r.e} for r in worst.itertuples()],
            'rows': {'measured': d.y.round(4).tolist(), 'predicted': d.p.round(4).tolist(), 'surface': d.surface.tolist(), 'fluid': d.fluid.tolist()},
            'record': {'dataset': key, 'citation': ds['ref'], 'kind': ds['kind'], 'file': rel, 'file_sha256': hashlib.sha256(f.read_bytes()).hexdigest(),
                       'fitted': ext[2] if ext else None, 'config': summ.get('spec'), 'note': summ.get('note'),
                       'code_sha256': summ.get('code_sha256'), 'env': summ.get('env'), 'commit': commits().get('files', {}).get(rel),
                       'reproduce': run or ('python -m di3.run ' + REFIT[model] if model in REFIT else 'cd package_v2.1 && python -m droplet.benchmark --workers 3')}}


@router.get('/api/validation')
def validation_index():
    return {k: {x: v[x] for x in v if x != 'group'} | {'models': _models(k), 'citation': registry.DATASETS[v['dataset']]['ref']} for k, v in SPLITS.items()}


@router.get('/api/validation/{split}')
def validation(split: Literal['loso', 'lofo', 'losfo', 'refh', 'external'], model: str | None = None):
    """Held-out predictions of one model on one split with metrics, group-bootstrap intervals and the record needed to repeat them."""
    known = _models(split); model = model or next(iter(known))
    if model not in known: raise HTTPException(404, f'no {split} result for {model!r}; known: {", ".join(known)}')
    return _validation(split, model)


# experiments/*: what each row of the leaderboard and the experiment registry comes from
@lru_cache(maxsize=1)
def _experiments():
    c = commits().get('files', {}); out = []
    for f in sorted(EXP.glob('*/summary.json')):
        s = json.loads(f.read_text()); s = s if isinstance(s, dict) else {}; n = f.parent.name; rel = str(f.relative_to(ROOT)); p = f.parent / 'loso_predictions.csv'
        ok = None
        if 'loso' in s and p.exists():
            d = pd.read_csv(p); ok = bool(abs(np.sqrt(((np.exp(d.mu) - d.beta) ** 2).mean()) - s['loso']['rmse']) < 1e-9)
        out.append({'name': n, 'note': s.get('note') if isinstance(s.get('note'), str) else None, 'target': s.get('target', 'beta') if 'spec' in s else None,
                    'split': None if 'spec' not in s else {'gly': 'LOFO', 'combo': 'LOSFO'}.get(s.get('split'), 'LOSO'),
                    'config': s.get('spec'), 'code_sha256': s.get('code_sha256'), 'env': s.get('env'), 'wall_s': s.get('cost', {}).get('wall_seconds'),
                    'rmse': s['loso']['rmse'] if 'loso' in s else None, 'recomputed': ok, 'commit': c.get(rel), 'path': rel, 'report': next((x.name for x in f.parent.glob('*REPORT*.md')), None)})
    return out


LICENCE = {'moze2025': None, 'panjan2026': 'CC BY 4.0', 'xie2025': 'CC BY 4.0', 'rostami2025': 'CC BY 4.0', 'heitmeier2025': 'CC BY 4.0', 'kamal2024': 'CC BY 4.0',
           'mobaseri2026': 'CC0 1.0', 'avni2026': None, 'biroun2023': 'CC BY (article)', 'mobaseri2025': 'CC BY-NC-ND 4.0 (article)', 'zhao2026': 'CC BY 4.0',
           'basilisk_sweep': 'own data'}  # from each SOURCE.md; None = not recorded


@lru_cache(maxsize=1)
def _datasets():
    out = []
    for k, d in registry.DATASETS.items():
        p = ROOT / d['path']; fs = sorted(f for f in (p / 'raw' if (p / 'raw').exists() else p).rglob('*') if f.is_file() and f.suffix != '.md')
        h = hashlib.sha256(); [h.update(hashlib.sha256(f.read_bytes()).digest()) for f in fs]
        used = [x['label'] for x in registry.PHENOMENA if k in x['data']]
        out.append({'key': k, **d, 'licence': LICENCE[k], 'files': len(fs), 'sha256': h.hexdigest() if fs else None, 'used_by': used, 'source_note': (p / 'SOURCE.md').exists()})
    return out


@lru_cache(maxsize=1)
def _checks():
    rel = json.loads((V21 / 'models/release.json').read_text())['data_hashes']; have = {hashlib.sha256(f.read_bytes()).hexdigest() for f in (V21 / 'data/raw').glob('*')}
    good = sum(v in have for v in rel.values()); X = _experiments(); runs = [x for x in X if x['config']]; rec = [x for x in X if x['recomputed'] is not None]
    ids = {hashlib.sha256(pd.read_csv(EXP / x['name'] / 'loso_predictions.csv').row_id.sort_values().to_numpy().tobytes()).hexdigest() for x in runs if x['target'] == 'beta'}
    log = (ROOT / 'CHANGELOG.md').read_text() if (ROOT / 'CHANGELOG.md').exists() else ''; man = json.loads((STATUS / 'manual.json').read_text())
    c = lambda k, label, ok, detail, how='checked now': {'key': k, 'label': label, 'ok': bool(ok), 'detail': detail, 'how': how}
    return [c('hashes', 'Dataset hashes recorded', good == len(rel), f'{good} of {len(rel)} raw training files match the hashes stored in release.json'),
            c('configs', 'Experiment configurations saved', all(x['code_sha256'] for x in runs), f'{len(runs)} model runs store their configuration and a hash of the code'),
            c('splits', 'Splits fixed', len(ids) == 1, f'every βmax run was scored on the same rows ({len(ids)} distinct row set)'),
            c('metrics', 'Metrics follow from saved predictions', all(x['recomputed'] for x in rec), f'RMSE recomputed for {len(rec)} runs, {sum(x["recomputed"] for x in rec)} equal the stored value'),
            c('notes', 'Release notes written', f'## {__version__}' in log, f'CHANGELOG.md {"has" if f"## {__version__}" in log else "has no"} entry for {__version__}'),
            *(c(m['key'], m['label'], m['ok'], m['detail'], f'recorded {m["date"]}') for m in man)]


@router.get('/api/leaderboard')
def leaderboard():
    """experiments/leaderboard/leaderboard.csv. The loso_* columns hold the metrics of the split named in the row."""
    d = pd.read_csv(EXP / 'leaderboard/leaderboard.csv').rename(columns={f'loso_{k}': k for k in ('rmse', 'mae', 'r2')} | {'loso_worst_surface_rmse': 'worst_rmse', 'loso_cov90_nominal': 'coverage90'})
    d['label'] = [LABEL.get(m.split('__')[0]) or str(n).split(' [')[0] for m, n in zip(d.model, d.note, strict=True)]; c = commits().get('files', {}); d['commit'] = [c.get(f'experiments/{m}/summary.json') for m in d.model]
    return {'dataset': MOZE, 'citation': registry.DATASETS[MOZE]['ref'], 'dataset_sha256': next(x['sha256'] for x in _datasets() if x['key'] == MOZE), 'rows': json.loads(d.to_json(orient='records'))}


@router.get('/api/programme')
def programme():
    """Datasets, experiments, checks, tests and roadmap for the research dashboard."""
    load = lambda n: json.loads((STATUS / f'{n}.json').read_text()) if (STATUS / f'{n}.json').exists() else None
    return {'version': __version__, 'deployed_experiment': DEPLOYED, 'head': commits().get('head'), 'datasets': _datasets(), 'experiments': _experiments(),
            'checks': _checks(), 'tests': load('tests'), 'roadmap': load('roadmap')}
