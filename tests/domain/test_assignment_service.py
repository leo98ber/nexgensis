from __future__ import annotations

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.services.assignment_service import AssignmentService
from fastbox.domain.value_objects.location import Location


def _make_agent(agent_id: str, x: float, y: float) -> Agent:
    return Agent(id=agent_id, current_location=Location(x=x, y=y))


def _make_warehouse(warehouse_id: str, x: float, y: float) -> Warehouse:
    return Warehouse(id=warehouse_id, location=Location(x=x, y=y))


def test_assign_packages_to_nearest_agent() -> None:
    service = AssignmentService()

    agents = [
        _make_agent("A1", 0, 0),
        _make_agent("A2", 100, 100),
    ]

    warehouses = {
        "W1": _make_warehouse("W1", 5, 5),
    }

    packages = [
        Package(id="P1", warehouse_id="W1", destination=Location(x=10, y=10)),
    ]

    assignments = service.assign_packages_to_agents(agents, packages, warehouses)

    assert assignments["A1"] == packages
    assert assignments["A2"] == []


def test_assign_packages_with_distances_matches_assignments() -> None:
    service = AssignmentService()

    agents = [
        _make_agent("A1", 0, 0),
        _make_agent("A2", 100, 100),
    ]

    warehouses = {
        "W1": _make_warehouse("W1", 0, 0),
    }

    packages = [
        Package(id="P1", warehouse_id="W1", destination=Location(x=10, y=10)),
    ]

    distances = service.assign_packages_with_distances(agents, packages, warehouses)

    # Only A1 should have distance for P1
    assert "P1" in distances["A1"]
    assert distances["A2"] == {}
