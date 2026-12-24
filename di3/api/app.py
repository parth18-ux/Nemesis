import json
import time
import uuid
from contextlib import asynccontextmanager
from typing import Annotated, Literal

import numpy as np
import structlog
from fastapi import FastAPI, File, Form, HTTPException, Query, Request, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from .. import EXP, V21, __version__, jobs, registry
from . import design as dz
from . import explorer
from .schemas import CFDIn, CompareIn, CurveIn, DesignIn, ImpactIn, ModelsIn, PredictIn, RecommendIn, WettabilityIn
from .service import Service

structlog.configure(processors=[structlog.contextvars.merge_contextvars, structlog.processors.add_log_level,
                                structlog.processors.TimeStamper(fmt='iso'), structlog.processors.JSONRenderer()])
log = structlog.get_logger()
state = {}

def v21():
    if 'v21' not in state:
        from droplet.predict import Predictor
        state['v21'] = Predictor()
    return state['v21']

def svc():
    # loaded on first use as well as at startup, because serverless runtimes may skip lifespan events
    if 'svc' not in state: state['svc'] = Service()
    return state['svc']

@asynccontextmanager
async def lifespan(app):
    svc(); log.info('models_loaded', models=['unified', 'reliability', 'wettability']); yield

app = FastAPI(title='Droplet Intelligence', version=__version__, lifespan=lifespan)

@app.middleware('http')
async def request_id(request: Request, call_next):
    rid = request.headers.get('x-request-id') or uuid.uuid4().hex[:12]
    structlog.contextvars.bind_contextvars(request_id=rid); t0 = time.perf_counter()
    try:
        resp = await call_next(request)
    except Exception:
        log.exception('unhandled_error', path=request.url.path)
        resp = JSONResponse({'error': 'internal error', 'request_id': rid}, status_code=500)
    resp.headers['x-request-id'] = rid
    log.info('request', method=request.method, path=request.url.path, status=resp.status_code, ms=round(1000 * (time.perf_counter() - t0), 1))
    structlog.contextvars.clear_contextvars(); return resp

@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError):
    # the offending input is left out: it may be NaN or Infinity, which JSON cannot carry
    return JSONResponse({'error': 'invalid input', 'detail': [{'loc': e['loc'], 'msg': e['msg']} for e in exc.errors()]}, status_code=422)

def stored(kind, params, result, response: Response):
    response.headers['x-run-id'] = jobs.record(kind, params, result); return result

@app.get('/api/health')
def health():
    s = svc(); return {'status': 'ok', 'version': __version__, 'models': {k: c['version'] for k, c in (('unified', s.cu), ('reliability', s.cr), ('wettability', s.cw))}}

@app.get('/api/models')
def models():
    s = svc(); return {k: {x: c[x] for x in c if x != 'state' and x != 'loso_sd_sorted'} for k, c in (('unified', s.cu), ('reliability', s.cr), ('wettability', s.cw))}

@app.get('/api/surfaces')
def surfaces():
    return svc().desc

def _predict(body: dict, model: str):
    """v2.1 candidates go through the frozen v2.1 Predictor (parity exact); unified_laan is the experimental DI3 model."""
    if model == 'unified_laan':
        try: q = PredictIn(**body)
        except ValidationError as e: raise RequestValidationError(e.errors()) from None
        try: return svc().predict(q)
        except KeyError as e: raise HTTPException(422, str(e.args[0])) from None
    try: return v21().predict(body | {'model': model})
    except (ValueError, KeyError) as e: raise HTTPException(422, str(e.args[0]) if e.args else 'invalid input') from None

@app.post('/api/predict')
def predict(p: ImpactIn, response: Response):
    """v2.1 request fields: D_mm, V, rho, mu, sigma, surface, optional model (default baseline) and custom geometry."""
    body = p.model_dump(exclude={'model'}, exclude_none=True)
    return stored('predict', p.model_dump(exclude_none=True), _predict(body, p.model), response)

@app.post('/api/compare')
def compare_models(p: ModelsIn, response: Response):
    """The same impact through every model."""
    body = p.model_dump(exclude={'models', 'model'}, exclude_none=True)
    out = [_predict(body, m) | {'model': m} for m in p.models]
    return stored('compare', p.model_dump(exclude_none=True), out, response)

@app.get('/api/phenomena')
def phenomena():
    """Every droplet phenomenon with its model, data provenance, evidence files and validation status (di3.registry)."""
    return {'status_levels': registry.STATUS, 'phenomena': registry.PHENOMENA, 'datasets': registry.DATASETS}

@app.get('/api/route')
def route(phenomenon: str, rheology: str = 'newtonian'):
    r = registry.route(phenomenon, rheology)
    if 'known' in r: raise HTTPException(404, r['reason'])
    return r

@app.get('/api/metadata')
def metadata():
    s = svc()
    return {'version': __version__, 'default_model': 'baseline', 'release': v21().release,
            'experimental': {'unified_laan': {k: s.cu[k] for k in ('name', 'version') if k in s.cu}}}

RESULTS = {p.stem: p for d in (V21 / 'results', V21 / 'results' / 'sem') for p in d.glob('*.json')}
# research programme results shown on the site (B5 inverse problem, B6 splash onset)
RESULTS |= {'b5_inverse': EXP / 'b5_inverse/summary.json', 'b5_viscosity': EXP / 'b5_inverse/lofo_viscosity.json', 'b6_splash': EXP / 'b6_splash/summary.json',
            'g1_fluid_transfer': EXP / 'g1_fluid_transfer/summary.json', 'g2_wet_transfer': EXP / 'g2_wet_transfer/summary.json',
            'fluids': EXP / 'fluids/catalogue.json'}
RESULTS |= {k: EXP / f'{k}/summary.json' for k in ('r1_rheo_impact', 'c3_coalescence_cross', 'v1_cfd_validation', 'y1_yield_stress',
                                                     's2_splash_rg', 'u1_dst_impact', 'u2_transfer_interval', 'v2_ve_impact',
                                                     'v3_ve_correction', 'x1_xanthan_impact')}

@app.get('/api/results/{name}')
def results(name: str):
    if name not in RESULTS: raise HTTPException(404, f'unknown result; known: {", ".join(sorted(RESULTS))}')
    return JSONResponse(json.loads(RESULTS[name].read_text()))

@app.post('/api/predict/curve')
def predict_curve(p: CurveIn, response: Response):
    """beta_max against impact speed for one fluid and surface (the October paper's Fig. 9b). Stored as one run."""
    base = p.model_dump(exclude={'V_min', 'V_max', 'n'}); out = []
    for v in np.linspace(p.V_min, p.V_max, p.n):
        try: r = svc().predict(PredictIn(**base | {'V': float(v)}))
        except KeyError as e: raise HTTPException(422, str(e.args[0])) from None
        out.append({'V': float(v), 'beta_max': r['beta_max'], 'lower': r['interval90']['lower'], 'upper': r['interval90']['upper'],
                    'within': r['reliability']['status'] == 'within_validated_domain'})
    return stored('curve', p.model_dump(), out, response)

@app.post('/api/wettability')
@app.post('/api/wettability/predict')
def wettability(p: WettabilityIn, response: Response):
    return stored('wettability', p.model_dump(), svc().wettability(p), response)

@app.post('/api/rank')
def rank(p: CompareIn, response: Response):
    try: r = dz.compare(svc(), p)
    except KeyError as e: raise HTTPException(422, str(e.args[0])) from None
    return stored('rank', p.model_dump(), r, response)

@app.post('/api/design')
def design(p: DesignIn, response: Response):
    return stored('design', p.model_dump(), dz.design(svc(), p), response)

@app.post('/api/recommend')
def recommend(p: RecommendIn, response: Response):
    return stored('recommend', p.model_dump(), dz.recommend(svc(), p), response)

EXPERIMENTS = V21 / 'data' / 'experiments.csv'
SORTABLE = ('row_id', 'surface', 'glycerol', 'D', 'V', 'Re', 'We', 'beta', 'phi', 'split')

@app.get('/api/data')
def data(surface: str | None = None, glycerol: int | None = None, split: Literal['textured', 'REF-H'] | None = None,
         sort: Literal[SORTABLE] = 'row_id', desc: bool = False, page: Annotated[int, Query(ge=1)] = 1, per_page: Annotated[int, Query(ge=1, le=500)] = 50):
    """The 1,623 Može et al. impacts: filter, sort, page."""
    import pandas as pd
    if 'exp' not in state: state['exp'] = pd.read_csv(EXPERIMENTS)
    d = state['exp']
    if surface: d = d[d.surface == surface]
    if glycerol is not None: d = d[d.glycerol == glycerol]
    if split: d = d[d.split == split]
    d = d.sort_values(sort, ascending=not desc, kind='stable')
    return {'total': len(d), 'page': page, 'per_page': per_page, 'rows': json.loads(d.iloc[(page - 1) * per_page: page * per_page].to_json(orient='records'))}

@app.get('/api/datasets')
def datasets():
    return {k: v | {'n_rows': len(explorer.frame(k))} for k, v in explorer.DATASETS.items()}

@app.get('/api/data/{name}')
def dataset(name: Literal['moze', 'panjan', 'loso', 'cfd'], surface: str | None = None, gly: int | None = None):
    return {'dataset': name, **explorer.DATASETS[name], 'rows': explorer.rows(name, svc().q, surface, gly)}

MAX_UPLOAD = 30 * 1024 * 1024

@app.post('/api/sem/measure')
async def sem_measure(file: Annotated[UploadFile, File()], response: Response, magnification: Annotated[float | None, Form(gt=0, le=1e6)] = None,
                      um_per_px: Annotated[float | None, Form(gt=0, le=1e3)] = None, spacing_um: Annotated[float | None, Form(gt=0, le=1e4)] = None,
                      crop_bottom_px: Annotated[int, Form(ge=0, le=5000)] = 0):
    import io

    import numpy as np
    from PIL import Image, UnidentifiedImageError

    from ..sem_measure import measure_image, um_per_px_from_mag
    if (magnification is None) == (um_per_px is None):
        raise HTTPException(422, 'give exactly one of magnification or um_per_px')
    data = await file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD: raise HTTPException(413, 'file larger than 30 MB')
    try:
        with Image.open(io.BytesIO(data)) as im:  # PIL raises DecompressionBombError past ~179 Mpx
            I = np.asarray(im.convert('L'), dtype=float)
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError):
        raise HTTPException(422, 'not a readable image (tif, png or jpg)') from None
    if crop_bottom_px: I = I[:-crop_bottom_px]
    if min(I.shape) < 64: raise HTTPException(422, 'image too small after crop (min 64 px)')
    sc = um_per_px if um_per_px else um_per_px_from_mag(magnification, I.shape[1])
    out = measure_image(I, sc, spacing_um)
    out['warning'] = ('Texture threshold was fixed on the Može et al. SEM images (720 and 2560 px wide). '
                      'Other microscopes or contrast settings are not validated.')
    params = {'filename': file.filename, 'bytes': len(data), 'magnification': magnification, 'um_per_px': um_per_px,
              'spacing_um': spacing_um, 'crop_bottom_px': crop_bottom_px}
    return stored('sem', params, out, response)

@app.post('/api/cfd', status_code=202)
@app.post('/api/cfd/jobs', status_code=202)
def cfd_submit(p: CFDIn):
    import os
    if not os.access(jobs.CFD_BIN, os.X_OK): raise HTTPException(503, 'CFD solver not built: run python -m di3.cli cfd-build')
    n = jobs.cfd_numbers(**p.model_dump())
    if not (1 <= n['We'] <= 200 and 10 <= n['Re'] <= 30000):  # range the solver setup was checked on (Results 4 swept We 8 to 120)
        raise HTTPException(422, f"We {n['We']:.1f} or Re {n['Re']:.0f} outside the supported range (We 1 to 200, Re 10 to 30000)")
    rid = jobs.submit_cfd(p.model_dump())
    return {'id': rid, 'status': jobs.get(rid)['status'], 'Re': n['Re'], 'We': n['We']}

@app.get('/api/cfd/jobs')
def cfd_list():
    return jobs.recent('cfd')

@app.get('/api/runs')
def runs(kind: Literal['predict', 'curve', 'wettability', 'compare', 'rank', 'design', 'recommend', 'sem', 'cfd'] | None = None,
         limit: Annotated[int, Query(ge=1, le=500)] = 50):
    return jobs.recent(kind, limit)

@app.get('/api/runs/{rid}')
@app.get('/api/cfd/jobs/{rid}')
@app.get('/api/cfd/{rid}')
def run_get(rid: str):
    r = jobs.get(rid)
    if r is None: raise HTTPException(404, 'no such run')
    return r

# The built front end (web/dist) is served at / when present; API routes above take precedence.
_WEB = __import__('pathlib').Path(__file__).resolve().parents[2] / 'web' / 'dist'
if _WEB.exists():
    from fastapi.staticfiles import StaticFiles
    app.mount('/', StaticFiles(directory=_WEB, html=True), name='web')
