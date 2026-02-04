from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]
DEFAULT_DATA_FILE = BASE_DIR / "data" / "data.json"


@dataclass(frozen=True)
class AppSettings:
    data_file: Path = DEFAULT_DATA_FILE
