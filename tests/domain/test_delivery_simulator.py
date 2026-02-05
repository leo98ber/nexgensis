from __future__ import annotations

import random
from typing import Dict, List

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.services.delivery_simulator import DeliverySimulator
from fastbox.domain.value_objects.location import Location


def _make_agent(agent_id: str, x: float, y: float) -> Agent:
    return Agent(id=agent_id, current_location=Location(x=x, y=y))


def _make_warehouse(warehouse_id: str, x: float, y: float) -> Warehouse:
    return Warehouse(id=warehouse_id, location=Location(x=x, y=y))


def _make_package(package_id: str, warehouse_id: str, x: float, y: float) -> Package:
    return Package(id=package_id, warehouse_id=warehouse_id, destination=Location(x=x, y=y))


def test_simulate_deliveries_respects_max_packages_per_agent(monkeypatch) -> None:
    simulator = DeliverySimulator()

    agents = [_make_agent("A1", 0, 0)]
    warehouses: Dict[str, Warehouse] = {"W1": _make_warehouse("W1", 0, 0)}
    packages: List[Package] = [
        _make_package("P1", "W1", 1, 1),
        _make_package("P2", "W1", 2, 2),
    ]
    assignments = {"A1": packages}

    # Make delays deterministic
    monkeypatch.setattr(random, "randint", lambda a, b: a)

    deliveries_by_agent = simulator.simulate_deliveries(
        agents=agents,
        assignments=assignments,
        warehouses=warehouses,
        max_packages_per_agent=1,
    )

    deliveries = deliveries_by_agent["A1"]
    assert len(deliveries) == 1
    assert deliveries[0].package.id == "P1"
