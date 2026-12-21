#!/usr/bin/env bash
# One command setup: ./install.sh [--full] [--cfd]
#   --full  also installs xgboost, torch (CPU) and pytest
#   --cfd   builds Basilisk from third_party/basilisk.tar.gz (needs gcc, make, flex, gawk)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
[ -d venv ] || "$PY" -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install -q -r package_v2.1/requirements-lock.txt
venv/bin/pip install -q -e .
for a in "$@"; do
  case "$a" in
    --full) venv/bin/pip install -q xgboost scikit-image openpyxl pytest hypothesis httpx2 && venv/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu || venv/bin/pip install -q torch ;;
    --cfd) venv/bin/di3 cfd-build ;;
  esac
done
venv/bin/di3 doctor
echo "Start the platform with: venv/bin/di3 serve"
