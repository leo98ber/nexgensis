from __future__ import annotations

from dataclasses import dataclass

from fastbox.domain.value_objects.location import Location


@dataclass
class Package:
    id: str
    warehouse_id: str
    destination: Location
    delivered: bool = False
