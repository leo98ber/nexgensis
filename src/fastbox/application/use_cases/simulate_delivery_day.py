from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import random

from fastbox.application.ports.repositories import AgentRepository, PackageRepository, WarehouseRepository
from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.delivery import Delivery
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.services.assignment_service import AssignmentService
from fastbox.domain.services.delivery_simulator import DeliverySimulator
from fastbox.domain.value_objects.location import Location


@dataclass
class InitialSimulationState:
    warehouses: List[Warehouse]
    agents: List[Agent]
    pending_packages: List[Package]
    deliveries_by_agent: Dict[str, List[Package]]


@dataclass
class AgentMetrics:
    agent_id: str
    packages_delivered: int
    total_distance: float
    efficiency: float
    total_time: float


class SimulateDeliveryDayUseCase:
    def __init__(
        self,
        agent_repository: AgentRepository,
        warehouse_repository: WarehouseRepository,
        package_repository: PackageRepository,
        assignment_service: AssignmentService | None = None,
        delivery_simulator: DeliverySimulator | None = None,
    ) -> None:
        self._agent_repository = agent_repository
        self._warehouse_repository = warehouse_repository
        self._package_repository = package_repository
        self._assignment_service = assignment_service or AssignmentService()
        self._delivery_simulator = delivery_simulator or DeliverySimulator()

    def initialize(self) -> InitialSimulationState:
        warehouses = self._warehouse_repository.list_all()
        agents = self._agent_repository.list_all()
        packages = self._package_repository.list_all()
        pending_packages = [package for package in packages if not package.delivered]
        deliveries_by_agent: Dict[str, List[Package]] = {agent.id: [] for agent in agents}
        return InitialSimulationState(
            warehouses=warehouses,
            agents=agents,
            pending_packages=pending_packages,
            deliveries_by_agent=deliveries_by_agent,
        )

    def assign_first_phase(
        self, initial_state: InitialSimulationState
    ) -> Dict[str, List[Package]]:
        """Assign each pending package to the nearest agent (phase 2).

        Uses Euclidean distance via the Location.value_object in the domain
        and the AssignmentService.
        """

        warehouse_map: Dict[str, Warehouse] = {
            warehouse.id: warehouse for warehouse in initial_state.warehouses
        }

        assignments = self._assignment_service.assign_packages_to_agents(
            agents=initial_state.agents,
            packages=initial_state.pending_packages,
            warehouses=warehouse_map,
        )

        return assignments

    def assignment_distances(
        self,
        initial_state: InitialSimulationState,
        assignments: Dict[str, List[Package]],
    ) -> Dict[str, Dict[str, float]]:
        """Compute distance from each agent to the warehouse of each assigned package."""

        warehouse_map: Dict[str, Warehouse] = {
            warehouse.id: warehouse for warehouse in initial_state.warehouses
        }

        distances: Dict[str, Dict[str, float]] = {agent.id: {} for agent in initial_state.agents}

        for agent in initial_state.agents:
            for package in assignments.get(agent.id, []):
                warehouse = warehouse_map[package.warehouse_id]
                distance = agent.current_location.distance_to(warehouse.location)
                distances[agent.id][package.id] = distance

        return distances

    def simulate_first_half(
        self,
        initial_state: InitialSimulationState,
        assignments: Dict[str, List[Package]],
        max_packages_per_agent: int = 2,
    ) -> Tuple[Dict[str, List[Delivery]], Dict[str, List[Package]]]:
        """Simulate first-half deliveries using current assignments.

        Returns a tuple of:
        - deliveries_by_agent: deliveries completed in this phase
        - remaining_assignments: packages still pending per agent
        """

        warehouse_map: Dict[str, Warehouse] = {
            warehouse.id: warehouse for warehouse in initial_state.warehouses
        }

        deliveries_by_agent = self._delivery_simulator.simulate_deliveries(
            agents=initial_state.agents,
            assignments=assignments,
            warehouses=warehouse_map,
            max_packages_per_agent=max_packages_per_agent,
        )

        remaining_assignments: Dict[str, List[Package]] = {}
        for agent in initial_state.agents:
            agent_packages = assignments.get(agent.id, [])
            remaining_assignments[agent.id] = agent_packages[max_packages_per_agent:]

        return deliveries_by_agent, remaining_assignments

    def add_midday_agent(
        self,
        initial_state: InitialSimulationState,
        agent_id: str = "A4",
    ) -> Agent:
        """Create a new agent that joins mid-day with a random starting position."""

        # Posición aleatoria de ejemplo dentro de un rango razonable
        x = random.randint(0, 100)
        y = random.randint(0, 100)
        location = Location(x=x, y=y)
        new_agent = Agent(id=agent_id, current_location=location)

        initial_state.agents.append(new_agent)
        initial_state.deliveries_by_agent[new_agent.id] = []

        return new_agent

    def reassign_remaining_packages(
        self,
        initial_state: InitialSimulationState,
        remaining_assignments: Dict[str, List[Package]],
    ) -> Dict[str, List[Package]]:
        """Recalculate assignments for packages not delivered after first half.

        Uses all current agents (including the newly added one).
        """

        # Aplanamos los paquetes restantes de todos los agentes
        remaining_packages: List[Package] = []
        for packages in remaining_assignments.values():
            remaining_packages.extend(packages)

        if not remaining_packages:
            return {agent.id: [] for agent in initial_state.agents}

        warehouse_map: Dict[str, Warehouse] = {
            warehouse.id: warehouse for warehouse in initial_state.warehouses
        }

        new_assignments = self._assignment_service.assign_packages_to_agents(
            agents=initial_state.agents,
            packages=remaining_packages,
            warehouses=warehouse_map,
        )

        return new_assignments

    def simulate_second_half(
        self,
        initial_state: InitialSimulationState,
        assignments: Dict[str, List[Package]],
    ) -> Dict[str, List[Delivery]]:
        """Simulate the second half of the day delivering all remaining packages."""

        warehouse_map: Dict[str, Warehouse] = {
            warehouse.id: warehouse for warehouse in initial_state.warehouses
        }

        deliveries_by_agent = self._delivery_simulator.simulate_deliveries(
            agents=initial_state.agents,
            assignments=assignments,
            warehouses=warehouse_map,
            max_packages_per_agent=None,
        )

        return deliveries_by_agent

    def compute_metrics(
        self,
        agents: List[Agent],
        deliveries_by_agent: Dict[str, List[Delivery]],
    ) -> Tuple[Dict[str, AgentMetrics], Optional[str]]:
        """Compute per-agent metrics and identify the best agent.

        - packages_delivered: number of deliveries completed
        - total_distance: sum of trip distances
        - efficiency: total_distance / packages_delivered
        - total_time: total_distance + sum of delays (bonus approximation)
        """

        metrics: Dict[str, AgentMetrics] = {}
        best_agent_id: Optional[str] = None
        best_efficiency: Optional[float] = None

        for agent in agents:
            deliveries = deliveries_by_agent.get(agent.id, [])
            packages_delivered = len(deliveries)
            total_distance = sum(float(d.distance) for d in deliveries)
            total_delay = sum(d.delay_minutes for d in deliveries)
            total_time = total_distance + total_delay
            efficiency = (
                total_distance / packages_delivered if packages_delivered else 0.0
            )

            metrics[agent.id] = AgentMetrics(
                agent_id=agent.id,
                packages_delivered=packages_delivered,
                total_distance=total_distance,
                efficiency=efficiency,
                total_time=total_time,
            )

            if packages_delivered:
                if best_efficiency is None or efficiency < best_efficiency:
                    best_efficiency = efficiency
                    best_agent_id = agent.id

        return metrics, best_agent_id
