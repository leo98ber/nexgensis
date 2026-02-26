from __future__ import annotations

import random
from typing import Dict, List

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.delivery import Delivery
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.value_objects.distance import Distance


class DeliverySimulator:
    """Orchestrates package deliveries for a set of agents."""

    def simulate_deliveries(
        self,
        agents: List[Agent],
        assignments: Dict[str, List[Package]],
        warehouses: Dict[str, Warehouse],
        max_packages_per_agent: int | None = None,
    ) -> Dict[str, List[Delivery]]:
        deliveries_by_agent: Dict[str, List[Delivery]] = {agent.id: [] for agent in agents}

        for agent in agents:
            agent_packages = assignments.get(agent.id, [])
            delivered_count = 0
            for package in agent_packages:
                if agent.is_full or (max_packages_per_agent is not None and delivered_count >= max_packages_per_agent):
                    break
                warehouse = warehouses[package.warehouse_id]
                trip_distance = agent.deliver_package(package, warehouse.location)
                delay = random.randint(5, 20)
                deliveries_by_agent[agent.id].append(
                    Delivery(
                        agent_id=agent.id,
                        package=package,
                        warehouse=warehouse,
                        distance=Distance(trip_distance),
                        delay_minutes=delay,
                    )
                )
                delivered_count += 1

        return deliveries_by_agent
