from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from fastbox.application.ports.repositories import AgentRepository, PackageRepository, WarehouseRepository
from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.services.assignment_service import AssignmentService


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
    ) -> None:
        self._agent_repository = agent_repository
        self._warehouse_repository = warehouse_repository
        self._package_repository = package_repository
        self._assignment_service = assignment_service or AssignmentService()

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
