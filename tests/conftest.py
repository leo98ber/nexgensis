from __future__ import annotations

import sys
from pathlib import Path

# Ensure src/ is on sys.path so we can import fastbox.*
ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
