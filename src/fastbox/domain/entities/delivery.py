from __future__ import annotations

from dataclasses import dataclass

from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.value_objects.distance import Distance


@dataclass
class Delivery:
    agent_id: str
    package: Package
    warehouse: Warehouse
    distance: Distance
    delay_minutes: int
