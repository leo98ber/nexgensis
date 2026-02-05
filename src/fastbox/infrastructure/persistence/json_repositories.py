from __future__ import annotations

from typing import List

from fastbox.application.ports.repositories import (AgentRepository,
                                                    PackageRepository,
                                                    WarehouseRepository)
from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse
from fastbox.domain.value_objects.location import Location
from fastbox.infrastructure.persistence.json_data_source import JsonDataSource


class JsonWarehouseRepository(WarehouseRepository):
    def __init__(self, data_source: JsonDataSource) -> None:
        self._data_source = data_source

    def list_all(self) -> List[Warehouse]:
        warehouses = []
        for warehouse_id, coordinates in self._data_source.warehouses().items():
            location = Location(x=coordinates[0], y=coordinates[1])
            warehouses.append(Warehouse(id=warehouse_id, location=location))
        return warehouses


class JsonAgentRepository(AgentRepository):
    def __init__(self, data_source: JsonDataSource) -> None:
        self._data_source = data_source

    def list_all(self) -> List[Agent]:
        agents = []
        for agent_id, coordinates in self._data_source.agents().items():
            location = Location(x=coordinates[0], y=coordinates[1])
            agents.append(Agent(id=agent_id, current_location=location))
        return agents


class JsonPackageRepository(PackageRepository):
    def __init__(self, data_source: JsonDataSource) -> None:
        self._data_source = data_source

    def list_all(self) -> List[Package]:
        packages = []
        for item in self._data_source.packages():
            destination_coordinates = item["destination"]
            destination = Location(x=destination_coordinates[0], y=destination_coordinates[1])
            packages.append(
                Package(
                    id=item["id"],
                    warehouse_id=item["warehouse"],
                    destination=destination,
                )
            )
        return packages
