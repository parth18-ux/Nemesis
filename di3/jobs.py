"""Background jobs: Huey queue on SQLite, plus a small run table (var/runs.db) that the API reads.
Start a worker with: python -m di3.cli worker. CFD outputs are SIMULATED values and are labelled so."""
import json
import os
import sqlite3
import subprocess
import time
import uuid
from contextlib import closing
from pathlib import Path

from huey import SqliteHuey

from . import ROOT

# serverless hosts (Vercel) only allow writes under /tmp; there the run history lasts only as long as the instance
VAR = Path(os.environ.get('DI3_VAR') or ('/tmp/di3' if os.environ.get('VERCEL') else ROOT / 'var')); VAR.mkdir(parents=True, exist_ok=True)
huey = SqliteHuey('di3', filename=str(VAR / 'huey.db'))
RUNS = VAR / 'runs.db'
CFD_BIN = os.environ.get('DI3_CFD_BIN', str(ROOT / 'cfd' / 'impact'))
G, RHO_AIR, MU_AIR = 9.81, 1.2, 1.8e-5

def _db():
    c = sqlite3.connect(RUNS, timeout=30)
    c.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, kind TEXT, params TEXT, status TEXT, result TEXT, error TEXT, created REAL, updated REAL)')
    return c

def _set(rid, **kw):
    kw['updated'] = time.time()
    with closing(_db()) as c, c:
        c.execute(f"UPDATE runs SET {', '.join(k + '=?' for k in kw)} WHERE id=?", [*kw.values(), rid])

def get(rid):
    with closing(_db()) as c:
        c.row_factory = sqlite3.Row; r = c.execute('SELECT * FROM runs WHERE id=?', (rid,)).fetchone()
    if r is None: return None
    r = dict(r); r['params'] = json.loads(r['params']); r['result'] = json.loads(r['result']) if r['result'] else None
    return r

def recent(kind=None, n=50):
    with closing(_db()) as c:
        q = 'SELECT id FROM runs' + (' WHERE kind=?' if kind else '') + ' ORDER BY created DESC LIMIT ?'
        ids = [x[0] for x in c.execute(q, (kind, n) if kind else (n,))]
    return [get(i) for i in ids]

def cfd_numbers(D_mm, V, rho, mu, sigma, theta, level, t_end, theta_rec=None, ln_ratio=0., tau=0.):
    D = D_mm / 1000.; We = rho * V**2 * D / sigma; Re = rho * V * D / mu
    return dict(Re=Re, We=We, args=[Re, We, theta, level, G * D / V**2, RHO_AIR / rho, MU_AIR / (rho * V * D), t_end,
                                       theta if theta_rec is None else theta_rec, ln_ratio, tau])

def record(kind, params, result):
    """Store a finished synchronous run (prediction, comparison, SEM measurement) so it can be listed and reloaded."""
    rid = uuid.uuid4().hex[:12]; now = time.time()
    with closing(_db()) as c, c:
        c.execute('INSERT INTO runs VALUES (?,?,?,?,?,?,?,?)', (rid, kind, json.dumps(params), 'done', json.dumps(result), None, now, now))
    return rid

def submit_cfd(params):
    rid = uuid.uuid4().hex[:12]; now = time.time()
    with closing(_db()) as c, c:
        c.execute('INSERT INTO runs VALUES (?,?,?,?,?,?,?,?)', (rid, 'cfd', json.dumps(params), 'queued', None, None, now, now))
    run_cfd(rid, params)
    return rid

@huey.task()
def run_cfd(rid, params):
    _set(rid, status='running'); n = cfd_numbers(**params)
    try:
        p = subprocess.run([CFD_BIN, *map(str, n['args'])], capture_output=True, text=True, timeout=3 * 3600)
        log = p.stderr
        f = p.stdout.strip().splitlines()[-1].split()  # last line: Re We theta level beta_max t_max
        ts = [tuple(map(float, x.split()[1:3])) for x in log.splitlines() if x.startswith('D ')]
        ts = ts[::max(1, len(ts) // 300)]  # about 300 points is enough for the plot
        res = {'beta_max': float(f[4]), 't_max': float(f[5]), 'Re': n['Re'], 'We': n['We'], 'kind': 'simulated',
               'series': {'t': [a for a, _ in ts], 'D_D0': [b for _, b in ts]}, 'time_unit': 'D0/V',
               'solver': 'Basilisk axisymmetric VOF, ' + ('Cox-Voinov dynamic angle' if params.get('ln_ratio') else 'static contact angle')}
        _set(rid, status='done', result=json.dumps(res))
    except Exception as e:  # keep the failure on the run record; the worker carries on
        tail = '\n'.join(x for x in (locals().get('log') or '').splitlines() if not x.startswith('D '))[-4000:]
        _set(rid, status='failed', error=(f'{type(e).__name__}: {e}'[:500] + ('\n--- solver log tail ---\n' + tail if tail else '')))
