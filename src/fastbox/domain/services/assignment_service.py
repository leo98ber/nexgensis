from __future__ import annotations

from typing import Dict, List

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse


class AssignmentService:
    """Domain service that assigns packages to agents."""

    def assign_packages_to_agents(
        self,
        agents: List[Agent],
        packages: List[Package],
        warehouses: Dict[str, Warehouse],
    ) -> Dict[str, List[Package]]:
        assignments: Dict[str, List[Package]] = {agent.id: [] for agent in agents}

        for package in packages:
            warehouse = warehouses[package.warehouse_id]
            # Only consider agents that are not full (delivered + currently assigned)
            available_agents = [
                a for a in agents 
                if len(a.packages_delivered) + len(assignments[a.id]) < a.capacity
            ]
            if not available_agents:
                continue

            nearest_agent = min(
                available_agents,
                key=lambda a: a.current_location.distance_to(warehouse.location),
            )
            assignments[nearest_agent.id].append(package)

        return assignments

    def assign_packages_with_distances(
        self,
        agents: List[Agent],
        packages: List[Package],
        warehouses: Dict[str, Warehouse],
    ) -> Dict[str, Dict[str, float]]:
        """Return per-agent, per-package distances to warehouse used for assignment."""

        distances: Dict[str, Dict[str, float]] = {agent.id: {} for agent in agents}
        assignments = self.assign_packages_to_agents(agents, packages, warehouses)

        for agent in agents:
            for package in assignments.get(agent.id, []):
                warehouse = warehouses[package.warehouse_id]
                distance = agent.current_location.distance_to(warehouse.location)
                distances[agent.id][package.id] = distance

        return distances
