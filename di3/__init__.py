"""Droplet Intelligence 3.0 research extensions. The frozen v2.1 package lives in package_v2.1/ and is imported, never modified."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
V21 = ROOT / 'package_v2.1'
if str(V21) not in sys.path:
    sys.path.insert(0, str(V21))
EXP = ROOT / 'experiments'
DEPLOYED = 'p5_unified_laan'  # Parth 14 Dec 2026: same LOSO as p5_unified, much better leave one fluid out (B3)
__version__ = '3.0.0.dev0'
