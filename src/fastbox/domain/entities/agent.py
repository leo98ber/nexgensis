from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from fastbox.domain.entities.package import Package
from fastbox.domain.value_objects.location import Location


@dataclass
class Agent:
    id: str
    current_location: Location
    packages_delivered: List[Package] = field(default_factory=list)
    total_distance: float = 0.0
    capacity: int = 3

    def deliver_package(self, package: Package, warehouse_location: Location) -> float:
        # Go to warehouse
        distance_to_warehouse = self.current_location.distance_to(warehouse_location)
        # Go to destiny
        distance_to_destination = warehouse_location.distance_to(package.destination)

        total_trip = distance_to_warehouse + distance_to_destination

        # Update state
        self.total_distance += total_trip
        self.current_location = package.destination
        self.packages_delivered.append(package)
        package.delivered = True

        return total_trip

    @property
    def efficiency(self) -> float:
        if not self.packages_delivered:
            return 0.0
        return self.total_distance / len(self.packages_delivered)

    @property
    def is_full(self) -> bool:
        return len(self.packages_delivered) >= self.capacity
