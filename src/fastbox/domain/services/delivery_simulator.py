from __future__ import annotations

from typing import Dict, List

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.delivery import Delivery
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.value_objects.distance import Distance


class DeliverySimulator:
    """Orquesta las entregas de paquetes para un conjunto de agentes."""

    def simulate_deliveries(
        self,
        agents: List[Agent],
        assignments: Dict[str, List[Package]],
        warehouses: Dict[str, Warehouse],
    ) -> Dict[str, List[Delivery]]:
        deliveries_by_agent: Dict[str, List[Delivery]] = {agent.id: [] for agent in agents}

        for agent in agents:
            agent_packages = assignments.get(agent.id, [])
            for package in agent_packages:
                warehouse = warehouses[package.warehouse_id]
                trip_distance = agent.deliver_package(package, warehouse.location)
                deliveries_by_agent[agent.id].append(
                    Delivery(
                        agent_id=agent.id,
                        package=package,
                        warehouse=warehouse,
                        distance=Distance(trip_distance),
                    )
                )

        return deliveries_by_agent
