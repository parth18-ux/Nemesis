# Graph Report - di3  (2026-12-13)

## Corpus Check
- 29 files · ~13,738 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 303 nodes · 814 edges · 11 communities (9 shown, 2 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 22 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `76ca063b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.py
- json
- GP
- di3/__init__.py
- numpy
- jobs.py
- pandas
- sem_measure.py
- numpy
- V21
- XGB

## God Nodes (most connected - your core abstractions)
1. `GP` - 32 edges
2. `data()` - 26 edges
3. `ImageDescGP` - 18 edges
4. `get()` - 13 edges
5. `run_refined()` - 13 edges
6. `Engine` - 12 edges
7. `sem_measure()` - 12 edges
8. `image_descriptors()` - 12 edges
9. `panjan()` - 12 edges
10. `pasandideh()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `cfd_submit()` --uses--> `CFDIn`  [INFERRED]
  di3/api/app.py → di3/api/schemas.py
- `doctor()` --calls--> `Service`  [INFERRED]
  di3/cli.py → di3/api/service.py
- `EnergyMeanGP` --uses--> `GP`  [INFERRED]
  di3/wetting.py → di3/gp.py
- `predict()` --uses--> `PredictIn`  [INFERRED]
  di3/api/app.py → di3/api/schemas.py
- `wettability()` --uses--> `WettabilityIn`  [INFERRED]
  di3/api/app.py → di3/api/schemas.py

## Import Cycles
- None detected.

## Communities (11 total, 2 thin omitted)

### Community 0 - "app.py"
Cohesion: 0.07
Nodes (31): cfd_list(), compare(), dataset(), datasets(), design(), health(), models(), predict() (+23 more)

### Community 1 - "json"
Cohesion: 0.09
Nodes (24): main(), save(), _inner(), qset(), run(), cfd_build(), doctor(), main() (+16 more)

### Community 2 - "GP"
Cohesion: 0.13
Nodes (6): fit(), ImageDescGP, CFDMeanGP, GP, k(), laan()

### Community 3 - "di3/__init__.py"
Cohesion: 0.11
Nodes (7): Engine, pcov(), fluid_family(), make_handler(), do_GET(), do_POST(), _send()

### Community 4 - "numpy"
Cohesion: 0.17
Nodes (12): bootstrap_delta(), loso(), panjan(), rmse(), run(), run_physics_wettability(), run_refined(), summarize() (+4 more)

### Community 5 - "jobs.py"
Cohesion: 0.14
Nodes (9): cfd_submit(), invalid(), request_id(), cfd_numbers(), _db(), record(), run_cfd(), _set() (+1 more)

### Community 6 - "pandas"
Cohesion: 0.13
Nodes (15): lifespan(), compare(), design(), families(), _matrix(), phi_for(), _rank(), recommend() (+7 more)

### Community 7 - "sem_measure.py"
Cohesion: 0.24
Nodes (7): img(), is_tif(), measure_image(), otsu(), period(), run(), texmask()

### Community 8 - "numpy"
Cohesion: 0.11
Nodes (13): cond_table(), ivr(), kmat(), post_cov(), replay(), run(), image_descriptors(), cfd_lnbeta() (+5 more)

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GP` connect `GP` to `numpy`, `json`, `numpy`, `pandas`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GP` (e.g. with `ImageDescGP` and `CFDMeanGP`) actually correct?**
  _`GP` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06896551724137931 - nodes in this community are weakly interconnected._
- **Why does `ImageDescGP` connect `GP` to `numpy`, `json`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.09433962264150944 - nodes in this community are weakly interconnected._
- **Should `GP` be split into smaller, more focused modules?**
  _Cohesion score 0.12561576354679804 - nodes in this community are weakly interconnected._
- **Should `di3/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._