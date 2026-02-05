from __future__ import annotations

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.value_objects.location import Location


def test_agent_deliver_package_updates_state_and_distance() -> None:
    warehouse_location = Location(x=0, y=0)
    destination = Location(x=3, y=4)
    package = Package(id="P1", warehouse_id="W1", destination=destination)
    agent = Agent(id="A1", current_location=Location(x=0, y=0))

    trip = agent.deliver_package(package, warehouse_location)

    assert trip == 5
    assert agent.current_location == destination
    assert agent.total_distance == 5
    assert package in agent.packages_delivered
    assert package.delivered is True


def test_agent_efficiency_is_zero_without_deliveries() -> None:
    agent = Agent(id="A1", current_location=Location(x=0, y=0))
    assert agent.efficiency == 0.0


def test_agent_efficiency_after_deliveries() -> None:
    warehouse_location = Location(x=0, y=0)
    destination = Location(x=0, y=3)
    package = Package(id="P1", warehouse_id="W1", destination=destination)
    agent = Agent(id="A1", current_location=Location(x=0, y=0))

    agent.deliver_package(package, warehouse_location)

    assert agent.efficiency == agent.total_distance / 1
