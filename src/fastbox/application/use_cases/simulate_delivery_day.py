from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from fastbox.application.ports.repositories import AgentRepository, PackageRepository, WarehouseRepository
from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.delivery import Delivery
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.services.assignment_service import AssignmentService
from fastbox.domain.services.delivery_simulator import DeliverySimulator


@dataclass
class InitialSimulationState:
    warehouses: List[Warehouse]
    agents: List[Agent]
    pending_packages: List[Package]
    deliveries_by_agent: Dict[str, List[Package]]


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
