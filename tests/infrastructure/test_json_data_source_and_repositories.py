from __future__ import annotations

from pathlib import Path

from fastbox.infrastructure.persistence.json_data_source import JsonDataSource
from fastbox.infrastructure.persistence.json_repositories import (
    JsonAgentRepository, JsonPackageRepository, JsonWarehouseRepository)


def _make_data_source() -> JsonDataSource:
    # tests/ is at project_root/tests, so parents[2] is the project root
    base_dir = Path(__file__).resolve().parents[2]
    data_file = base_dir / "data" / "data.json"
    return JsonDataSource(path=data_file)


def test_json_data_source_loads_sections() -> None:
    ds = _make_data_source()

    warehouses = ds.warehouses()
    agents = ds.agents()
    packages = ds.packages()

    assert "W1" in warehouses
    assert "A1" in agents
    assert any(p["id"] == "P1" for p in packages)


def test_json_repositories_create_domain_objects() -> None:
    ds = _make_data_source()

    warehouse_repo = JsonWarehouseRepository(ds)
    agent_repo = JsonAgentRepository(ds)
    package_repo = JsonPackageRepository(ds)

    warehouses = warehouse_repo.list_all()
    agents = agent_repo.list_all()
    packages = package_repo.list_all()

    assert warehouses
    assert agents
    assert packages

    assert warehouses[0].location is not None
    assert agents[0].current_location is not None
    assert packages[0].destination is not None
