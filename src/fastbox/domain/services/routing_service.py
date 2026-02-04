from __future__ import annotations

from fastbox.domain.value_objects.location import Location
from fastbox.domain.value_objects.distance import Distance


class RoutingService:
    """Servicio de dominio para cálculos de rutas y distancias."""

    def distance(self, origin: Location, destination: Location) -> Distance:
        return Distance(origin.distance_to(destination))
