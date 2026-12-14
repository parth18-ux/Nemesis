"""Jereb 2025 protocol check: random 80/20 row split (their split type) vs leave one surface out, same model (XGBoost, fixed params).
Shows how much a random split inflates R2 when replicates of one condition land in both train and test."""
import json, sys
import numpy as np
from di3.engine import data
from di3.candidates import XGB
out = {}
for tg in ['beta', 'tc', 'eta']:
    t, _ = data(tg); r2s = []
    for seed in range(5):
        te = np.random.default_rng(seed).random(len(t)) < .2
        m = XGB().fit(t[~te]); p = np.exp(m.predict(t[te])[0]); y = t.beta.values[te]
        r2s.append(1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2))
    out[tg] = {'random_80_20_r2_mean': float(np.mean(r2s)), 'r2_per_seed': [float(x) for x in r2s]}
json.dump(out, open(sys.argv[1], 'w'), indent=2); print(json.dumps(out, indent=1))
