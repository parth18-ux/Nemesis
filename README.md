# Nemesis: Droplet Intelligence 3.0

Central workspace for Parth Sharma's Droplet Intelligence project (Thapar Institute): GP prediction of droplet spreading on laser textured surfaces, plus the research programme modules (coalescence, video neck measurement, viscoelastic coalescence).

## Layout
| Path | What |
|---|---|
| `di3/` | Python package: models, research modules, FastAPI backend (`di3/api`) |
| `web/` | The web platform: React 19, strict TypeScript, Vite 8 ([details](#web-platform)) |
| `api/index.py` | Vercel entry point for the backend |
| `models_v3/` | Exported model bundles served by the API (deployed: unified + Laan) |
| `experiments/` | Result files behind every reported number (`summary.json`, predictions) |
| `package_v2.1/` | Frozen v2.1 release (code and data; weights are not in git) |
| `data_external/` | Processed public datasets with SOURCE.md files (raw videos and SEM TIFFs are not in git) |
| `cfd/`, `third_party/` | Basilisk impact case and vendored Basilisk source (simulated data, labelled as such) |
| `talk/`, `reports/` | Talk deck sources, reports |
| `tests/`, `tests_v3/`, `web/src/**/*.test.*`, `web/e2e` | pytest, Vitest and browser tests |
| `web_v3/`, `web_extras/` | Older front ends, kept for reference. `web_v3` calls `/api/v3/*`, which is not deployed |

## Run locally
```bash
./install.sh            # creates venv/ (add --cfd to build the Basilisk solver, --full for xgboost and test tools)
venv/bin/python -m pytest -q
venv/bin/uvicorn di3.api.app:app --port 8001     # backend
cd web && npm ci && npm run dev                   # front end on :5173, proxies /api to :8001
```

## Web platform
Twelve pages, each with its own address: Overview, Prediction lab, Model comparison, Wettability, Surface design, SEM lab, Data explorer, Research centre, Phenomena, CFD workspace, Video measurement and Run history.

- **Predictions come from the API.** The browser never computes a prediction, with one labelled exception: the private SEM reader uses the image only model in the browser, so an image need not be uploaded. Video frames are also read in the browser.
- **Default model:** the frozen v2.1 baseline. The other models are labelled preliminary or experimental, as their evidence says.
- **Numbers** on the Overview and Research pages are read from result files and model cards when the page opens.
- `src/api/` is the only code that talks to the backend (types, timeouts, cancellation, one error format, no automatic retry). `src/pages/` has one file per page, `src/charts/` the SVG charts, `src/styles/tokens.css` the dark and light themes.
- Set `VITE_API_BASE` at build time to use an API on another host. The default is `/api` on the same host. The page's content security policy allows only its own host, so extend `connect-src` in `web/vite.config.ts` as well.

| Endpoint | Used by |
|---|---|
| `GET /api/health` | Status, solver availability, run storage, upload limit |
| `GET /api/models`, `/surfaces`, `/metadata` | Model cards, surface descriptors, release limits and fluids |
| `POST /api/predict`, `/predict/curve`, `/compare` | Prediction lab, Model comparison |
| `POST /api/wettability/predict` | Wettability, CFD comparison |
| `POST /api/rank`, `/inverse`, `/design`, `/recommend` | Surface design |
| `POST /api/sem/measure` | SEM lab (30 MB and 40 million pixels at most; 4.4 MB on Vercel) |
| `GET /api/data`, `/datasets`, `/data/{name}`, `/results/{name}` | Data explorer, Research centre |
| `GET /api/validation`, `/validation/{split}`, `/leaderboard`, `/programme` | Experimental validation, Research dashboard |
| `GET /api/phenomena`, `/route` | Phenomena, Droplet physics lab |
| `POST /api/cfd/jobs`, `GET /api/cfd/jobs` | CFD workspace (503 without a solver) |
| `GET /api/runs`, `/runs/{id}` | Run history |

### Tests
```bash
cd web
npm test                 # component and client tests (answers recorded from the real API in src/test/fixtures)
npm run build            # type check and production build
npm run e2e              # browser journeys on the production build; starts the real API itself
```
The browser journeys need Playwright with Chromium: `npm i -g playwright && npx playwright install chromium`, then `NODE_PATH=$(npm root -g) npm run e2e`. They cover every page, failed requests, bad uploads, phone width, keyboard use and WCAG A and AA checks in both themes. `E2E_URL=https://...` runs them against a deployment.

## Run CFD locally
The public site cannot run the solver; it shows the saved level 8 sweep instead. To run your own cases, build Basilisk on Linux or macOS. Basilisk needs a Unix toolchain, so on Windows use WSL:

1. Windows only: in PowerShell as administrator run `wsl --install -d Ubuntu`, restart, open Ubuntu, and do every step below inside Ubuntu (keep the clone in the Linux home folder, not under `/mnt/c`).
2. `sudo apt update && sudo apt install -y build-essential flex gawk git python3-venv curl`
3. `git clone https://github.com/parth18-ux/Nemesis && cd Nemesis && ./install.sh --cfd`
4. Node 22 for the front end (Ubuntu's own nodejs is too old for Vite): `curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash`, reopen the terminal, `nvm install 22`, then `cd web && npm ci && npm run build && cd ..`
5. Terminal 1: `venv/bin/python -m di3.cli worker`. Terminal 2: `venv/bin/python -m di3.cli serve`
6. Open http://localhost:8001 in your Windows browser (WSL forwards localhost) and open the CFD workspace.

## Deploy on Vercel
Import this repository in Vercel and keep the defaults: `vercel.json` builds `web/` as a Vite site and serves the FastAPI backend from `api/index.py` at `/api/*`. Every push to `main` redeploys.
On Vercel, run history is kept in `/tmp` and resets when the instance restarts, CFD jobs return 503 because the solver and worker run only locally, and uploads are limited to 4.4 MB. The web app says all three where they matter.

## Data not in git
See [DATA.md](DATA.md).
