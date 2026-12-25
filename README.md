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

## Run CFD locally
The public site cannot run the solver; it shows the saved level 8 sweep instead. To run your own cases, build Basilisk on Linux or macOS. Basilisk needs a Unix toolchain, so on Windows use WSL:

1. Windows only: in PowerShell as administrator run `wsl --install -d Ubuntu`, restart, open Ubuntu, and do every step below inside Ubuntu (keep the clone in the Linux home folder, not under `/mnt/c`).
2. `sudo apt update && sudo apt install -y build-essential flex gawk git python3-venv curl`
3. `git clone https://github.com/parth18-ux/Nemesis && cd Nemesis && ./install.sh --cfd`
4. Node 22 for the front end (Ubuntu's own nodejs is too old for Vite): `curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash`, reopen the terminal, `nvm install 22`, then `cd web && npm ci && npm run build && cd ..`
5. Terminal 1: `venv/bin/python -m di3.cli worker`. Terminal 2: `venv/bin/python -m di3.cli serve`
6. Open http://localhost:8001 in your Windows browser (WSL forwards localhost) and use the CFD section.

## Deploy on Vercel
Import this repository in Vercel and keep the defaults: `vercel.json` builds `web/` as a Vite site and serves the FastAPI backend from `api/index.py` at `/api/*`. Every push to `main` redeploys.
On Vercel, run history is kept in `/tmp` and resets when the instance restarts, and CFD jobs return 503 because the solver and worker run only locally.

## Data not in git
See [DATA.md](DATA.md).
