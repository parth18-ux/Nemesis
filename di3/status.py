"""Write the status files that the research dashboard reads (di3/api/status/). A deployment has no git and no test runner,
so commit ids and the last test results are saved here at release time.

  venv/bin/python -m pytest tests tests_v3 --junitxml=/tmp/py.xml
  (cd web && npx vitest run --reporter=json --outputFile=/tmp/web.json && npm run e2e -- --json=/tmp/e2e.json)
  venv/bin/python -m di3.status --pytest /tmp/py.xml --vitest /tmp/web.json --e2e /tmp/e2e.json"""
import argparse
import datetime
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from . import ROOT

OUT = ROOT / 'di3/api/status'
git = lambda *a: subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def commits():
    """Last commit that changed each result file."""
    files, c = {}, None
    for line in git('log', '--format=@%h', '--name-only', '--', 'experiments', 'package_v2.1/results').splitlines():
        if line.startswith('@'): c = line[1:]
        elif line and line.endswith(('summary.json', 'predictions.csv', 'runs.csv')): files.setdefault(line, c)
    return {'head': git('rev-parse', '--short', 'HEAD').strip(), 'files': dict(sorted(files.items()))}


def pytest_suite(path):
    cases = []
    for t in ET.parse(path).getroot().iter('testcase'):
        sk = t.find('skipped'); bad = t.find('failure') is not None or t.find('error') is not None
        cases.append({'name': f'{t.get("classname")}::{t.get("name")}', 'state': 'fail' if bad else 'skip' if sk is not None else 'pass', 'reason': sk.get('message') if sk is not None else None})
    return suite('Python: API, models, frozen v2.1 parity', cases)


def vitest_suite(path):
    st = {'passed': 'pass', 'failed': 'fail'}
    return suite('Web: components, client, routing', [{'name': a['fullName'], 'state': st.get(a['status'], 'skip'), 'reason': None}
                                                      for f in json.loads(Path(path).read_text())['testResults'] for a in f['assertionResults']])


def suite(name, cases):
    n = lambda s: sum(c['state'] == s for c in cases)
    return {'name': name, 'pass': n('pass'), 'fail': n('fail'), 'skip': n('skip'), 'notable': [c for c in cases if c['state'] != 'pass']}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); [p.add_argument(f'--{k}') for k in ('pytest', 'vitest', 'e2e')]; a = p.parse_args()
    OUT.mkdir(exist_ok=True); (OUT / 'commits.json').write_text(json.dumps(commits(), indent=0) + '\n')
    s = [f(v) for f, v in ((pytest_suite, a.pytest), (vitest_suite, a.vitest), (lambda v: suite('Browser: journeys on the real API', json.loads(Path(v).read_text())), a.e2e)) if v]
    if s: (OUT / 'tests.json').write_text(json.dumps({'date': datetime.date.today().isoformat(), 'commit': git('rev-parse', '--short', 'HEAD').strip(), 'suites': s}, indent=1) + '\n')
