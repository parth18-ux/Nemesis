"""di3 command line: doctor (compatibility check), serve, cfd-build. Usage: python -m di3.cli doctor"""
import argparse
import importlib
import os
import platform
import shutil
import subprocess
import sys

from . import ROOT

NEEDS = {'numpy': '2.0', 'scipy': '1.13', 'pandas': '2.2', 'sklearn': '1.5', 'threadpoolctl': '3.5', 'matplotlib': '3.8',
         'fastapi': '0.110', 'uvicorn': '0.29', 'pydantic': '2.6', 'structlog': '24.1', 'huey': '2.5', 'multipart': '0.0.9'}
OPTIONAL = {'xgboost': 'XGBoost reference model', 'torch': 'v2.1 SEM CNN', 'pytest': 'test suite'}
BASILISK = ROOT / 'third_party' / 'basilisk' / 'src'

def _ver(v): return tuple(int(x) for x in v.split('.')[:2] if x.isdigit())

def doctor():
    rows = []; ok = lambda name, good, note='': rows.append((name, 'ok' if good else 'FAIL', note))
    ok('python >= 3.11', sys.version_info >= (3, 11), platform.python_version())
    for m, lo in NEEDS.items():
        try: v = importlib.import_module(m).__version__; ok(m, _ver(v) >= _ver(lo), v)
        except ImportError: ok(m, False, 'missing (required)')
    for m, why in OPTIONAL.items():
        try: v = importlib.import_module(m).__version__; rows.append((m, 'ok', v))
        except ImportError: rows.append((m, 'skip', f'missing, needed only for {why}'))
    try:
        from droplet.predict import Predictor
        P = Predictor(); [P.load(k) for k in P.release['candidates']]; ok('v2.1 weights (sha256)', True, f"{len(P.release['candidates'])} bundles")
        from .parity import TOL, cases, worst
        g = worst(P.predict); ok(f'v2.1 parity (tol {TOL:g})', g <= TOL, f'{len(cases())} cases, worst gap {g:.1e}')
    except Exception as e: ok('v2.1 weights and parity', False, str(e)[:80])
    try:
        from .api.service import Service
        s = Service(); ok('DI3 model bundles (sha256)', True, f"unified, reliability, wettability {s.cu['version']}")
    except Exception as e: ok('DI3 model bundles (sha256)', False, str(e)[:80])
    try:
        from .engine import data
        t, r = data(); ok('Može data', len(t) == 1498 and len(r) == 125, f'{len(t)} + {len(r)} rows')
    except Exception as e: ok('Može data', False, str(e)[:80])
    ok('Panjan data', (ROOT / 'data_external' / 'panjan2026').exists(), 'data_external/panjan2026')
    n = len(list((ROOT / 'data_external' / 'sem_tif').glob('*.tif*')))  # research only, kept out of git (DATA.md)
    rows.append(('SEM TIFFs (research)', 'ok' if n == 26 else 'skip', f'{n} of 26 in data_external/sem_tif'))
    qcc = BASILISK / 'qcc'
    rows.append(('Basilisk qcc (CFD)', 'ok' if qcc.exists() else 'skip', str(qcc) if qcc.exists() else 'run: python -m di3.cli cfd-build'))
    for tool in ['gcc', 'make', 'flex', 'gawk']:
        rows.append((f'{tool} (CFD build)', 'ok' if shutil.which(tool) else 'skip', shutil.which(tool) or 'missing, needed only to build Basilisk'))
    w = max(len(r[0]) for r in rows)
    for n, s, note in rows: print(f'{n:<{w}}  {s:<4}  {note}')
    bad = [r for r in rows if r[1] == 'FAIL']; print(f"\n{'All required checks pass.' if not bad else f'{len(bad)} required check(s) failed.'}")
    return 1 if bad else 0

def cfd_build():
    """Unpack third_party/basilisk.tar.gz and build qcc; then compile cfd/impact.c."""
    tp = ROOT / 'third_party'
    if not BASILISK.exists():
        subprocess.run(['tar', 'xzf', 'basilisk.tar.gz'], cwd=tp, check=True)
    cfg = BASILISK / 'config'
    if not cfg.exists(): cfg.symlink_to('config.gcc')
    env = dict(os.environ, BASILISK=str(BASILISK), PATH=os.environ['PATH'] + os.pathsep + str(BASILISK))
    subprocess.run(['make', '-k', '-j4'], cwd=BASILISK, env=env)  # -k: optional GPU targets fail harmlessly
    subprocess.run(['make', 'qcc'], cwd=BASILISK, env=env, check=True)
    subprocess.run([str(BASILISK / 'qcc'), '-O2', '-disable-dimensions', 'impact.c', '-o', 'impact', '-lm'], cwd=ROOT / 'cfd', env=env, check=True)
    print('Basilisk built; cfd/impact ready.')

def main():
    p = argparse.ArgumentParser(prog='di3'); s = p.add_subparsers(dest='cmd', required=True)
    s.add_parser('doctor', help='check installation and compatibility')
    s.add_parser('cfd-build', help='build Basilisk and the impact case')
    w = s.add_parser('worker', help='run background jobs (CFD)'); w.add_argument('-w', '--workers', type=int, default=1)
    sv = s.add_parser('serve', help='run the platform'); sv.add_argument('--port', type=int, default=8001)
    a = p.parse_args()
    if a.cmd == 'doctor': sys.exit(doctor())
    if a.cmd == 'cfd-build': return cfd_build()
    if a.cmd == 'worker':
        from .jobs import huey
        return huey.create_consumer(workers=a.workers, worker_type='thread').run()
    import uvicorn
    uvicorn.run('di3.api.app:app', host='127.0.0.1', port=a.port)

if __name__ == '__main__':
    main()
