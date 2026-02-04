from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class JsonDataSource:
    path: Path
    _cache: Dict[str, Any] = field(default_factory=dict, init=False, repr=False)

    def _load_data(self) -> Dict[str, Any]:
        if not self._cache:
            text = self.path.read_text(encoding="utf-8")
            self._cache = json.loads(text)
        return self._cache

    def warehouses(self) -> Dict[str, List[float]]:
        data = self._load_data()
        return data.get("warehouses", {})

    def agents(self) -> Dict[str, List[float]]:
        data = self._load_data()
        return data.get("agents", {})

    def packages(self) -> List[Dict[str, Any]]:
        data = self._load_data()
        return data.get("packages", [])
