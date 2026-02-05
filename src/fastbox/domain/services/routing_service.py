from __future__ import annotations

from fastbox.domain.value_objects.location import Location
from fastbox.domain.value_objects.distance import Distance


class RoutingService:
    """Domain service for route and distance calculations."""

    def distance(self, origin: Location, destination: Location) -> Distance:
        return Distance(origin.distance_to(destination))
