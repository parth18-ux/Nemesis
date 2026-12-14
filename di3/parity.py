"""Parity: the frozen v2.1 Predictor must reproduce package_v2.1/results/parity_cases.json (the browser and API are checked against the same file)."""
import json

from . import V21

CASES = V21 / 'results' / 'parity_cases.json'
TOL = 1e-9

def cases(): return json.loads(CASES.read_text())

def worst(predict):
    """Largest absolute gap over beta_max, interval ends, mu_log and sd_log; predict(input) -> v2.1 style dict."""
    gap = 0.0
    for c in cases():
        got, exp = predict(c['input']), c['expected']
        for a, b in [(got['beta_max'], exp['beta_max']), (got['interval']['lower'], exp['interval']['lower']), (got['interval']['upper'], exp['interval']['upper']),
                     (got['mu_log'], exp['mu_log']), (got['sd_log'], exp['sd_log'])]:
            gap = max(gap, abs(a - b))
    return gap
