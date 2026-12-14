# Nemesis: Droplet Intelligence 3.0

Central workspace for Parth Sharma's Droplet Intelligence project (Thapar Institute): GP prediction of droplet spreading on laser textured surfaces, plus the research programme modules (coalescence, video neck measurement, viscoelastic coalescence).

## Layout
| Path | What |
|---|---|
| `di3/` | Python package: models, research modules, FastAPI backend (`di3/api`) |
| `web/` | React + TypeScript + Vite front end (Predict, SEM, CFD, Design, Data, Runs panels) |
| `api/index.py` | Vercel entry point for the backend |
| `models_v3/` | Exported model bundles served by the API (deployed: unified + Laan) |
| `experiments/` | Result files behind every reported number (`summary.json`, predictions) |
| `package_v2.1/` | Frozen v2.1 release (code and data; weights are not in git) |
| `data_external/` | Processed public datasets with SOURCE.md files (raw videos and SEM TIFFs are not in git) |
| `cfd/`, `third_party/` | Basilisk impact case and vendored Basilisk source (simulated data, labelled as such) |
| `paper/`, `talk/`, `reports/` | Paper sources, talk deck sources, reports |
| `tests/`, `tests_v3/`, `web/src/test`, `web/e2e` | pytest, Vitest and browser tests |
| `graphify-out/` | Code knowledge graph |

## Run locally
```bash
./install.sh            # creates venv/ (add --cfd to build the Basilisk solver, --full for xgboost and test tools)
venv/bin/python -m pytest -q
venv/bin/uvicorn di3.api.app:app --port 8001     # backend
cd web && npm ci && npm run dev                   # front end on :5173, proxies /api to :8001
```

## Deploy on Vercel
Import this repository in Vercel and keep the defaults: `vercel.json` builds `web/` as a Vite site and serves the FastAPI backend from `api/index.py` at `/api/*`. Every push to `main` redeploys.
On Vercel, run history is kept in `/tmp` and resets when the instance restarts, and CFD jobs return 503 because the solver and worker run only locally.

## Data not in git
See [DATA.md](DATA.md).
