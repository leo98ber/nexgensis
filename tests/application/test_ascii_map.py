from __future__ import annotations

from types import SimpleNamespace

from fastbox.application.ascii_map import build_ascii_map
from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.delivery import Delivery
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.value_objects.distance import Distance
from fastbox.domain.value_objects.location import Location


def test_build_ascii_map_contains_legend_and_markers() -> None:
    warehouse = Warehouse(id="W1", location=Location(x=0, y=0))
    agent = Agent(id="A1", current_location=Location(x=10, y=10))
    package = Package(id="P1", warehouse_id="W1", destination=Location(x=20, y=20))
    delivery = Delivery(
        agent_id="A1",
        package=package,
        warehouse=warehouse,
        distance=Distance(10.0),
        delay_minutes=5,
    )

    initial_state = SimpleNamespace(warehouses=[warehouse], agents=[agent])
    deliveries_by_agent = {"A1": [delivery]}

    ascii_map = build_ascii_map(initial_state, deliveries_by_agent)

    assert "Legend:" in ascii_map
    assert "W" in ascii_map
    assert "*" in ascii_map
