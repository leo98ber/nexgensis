from __future__ import annotations

from dataclasses import dataclass

from fastbox.domain.value_objects.location import Location


@dataclass
class Warehouse:
    id: str
    location: Location
