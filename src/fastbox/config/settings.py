from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[3]
DEFAULT_DATA_FILE = BASE_DIR / "data" / "data.json"
REPORTS_DIR = BASE_DIR / "reports"
REPORT_JSON_PATH = REPORTS_DIR / "report.json"
BEST_AGENT_CSV_PATH = REPORTS_DIR / "best_agent.csv"


@dataclass(frozen=True)
class AppSettings:
    data_file: Path = DEFAULT_DATA_FILE
