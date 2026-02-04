from __future__ import annotations

from typing import Dict, List

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse


class AssignmentService:
    """Servicio de dominio: asigna paquetes a agentes"""

    def assign_packages_to_agents(
        self,
        agents: List[Agent],
        packages: List[Package],
        warehouses: Dict[str, Warehouse],
    ) -> Dict[str, List[Package]]:
        assignments: Dict[str, List[Package]] = {agent.id: [] for agent in agents}

        for package in packages:
            warehouse = warehouses[package.warehouse_id]
            nearest_agent = min(
                agents,
                key=lambda a: a.current_location.distance_to(warehouse.location),
            )
            assignments[nearest_agent.id].append(package)

        return assignments
