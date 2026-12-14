"""Vercel entry point: the whole DI3 FastAPI app as one Python function (vercel.json rewrites /api/* here)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from di3.api.app import app  # noqa: E402,F401
