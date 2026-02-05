from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol, Tuple

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.delivery import Delivery
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse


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


class SimulateDeliveryDayUseCaseProtocol(Protocol):
    def initialize(self) -> InitialSimulationState:
        ...

    def assign_first_phase(
        self, initial_state: InitialSimulationState
    ) -> Dict[str, List[Package]]:
        ...

    def assignment_distances(
        self,
        initial_state: InitialSimulationState,
        assignments: Dict[str, List[Package]],
    ) -> Dict[str, Dict[str, float]]:
        ...

    def simulate_first_half(
        self,
        initial_state: InitialSimulationState,
        assignments: Dict[str, List[Package]],
        max_packages_per_agent: int = 2,
    ) -> Tuple[Dict[str, List[Delivery]], Dict[str, List[Package]]]:
        ...

    def add_midday_agent(
        self,
        initial_state: InitialSimulationState,
        agent_id: str = "A4",
    ) -> Agent:
        ...

    def reassign_remaining_packages(
        self,
        initial_state: InitialSimulationState,
        remaining_assignments: Dict[str, List[Package]],
    ) -> Dict[str, List[Package]]:
        ...

    def simulate_second_half(
        self,
        initial_state: InitialSimulationState,
        assignments: Dict[str, List[Package]],
    ) -> Dict[str, List[Delivery]]:
        ...

    def compute_metrics(
        self,
        agents: List[Agent],
        deliveries_by_agent: Dict[str, List[Delivery]],
    ) -> Tuple[Dict[str, AgentMetrics], Optional[str]]:
        ...
