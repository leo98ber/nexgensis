from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Distance:
    value: float

    def __float__(self) -> float:  # pragma: no cover - trivial
        return self.value
