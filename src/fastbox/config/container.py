
from __future__ import annotations

from fastbox.application.ports.use_cases import \
    SimulateDeliveryDayUseCaseProtocol
from fastbox.application.use_cases.simulate_delivery_day import \
    SimulateDeliveryDayUseCase
from fastbox.config.settings import AppSettings
from fastbox.infrastructure.persistence.json_data_source import JsonDataSource
from fastbox.infrastructure.persistence.json_repositories import (
    JsonAgentRepository, JsonPackageRepository, JsonWarehouseRepository)


def build_simulate_delivery_day_use_case(
    settings: AppSettings | None = None,
) -> SimulateDeliveryDayUseCaseProtocol:
    """Build the main use case wired to JSON-based repositories."""

    if settings is None:
        settings = AppSettings()

    data_source = JsonDataSource(path=settings.data_file)
    agent_repository = JsonAgentRepository(data_source)
    warehouse_repository = JsonWarehouseRepository(data_source)
    package_repository = JsonPackageRepository(data_source)

    return SimulateDeliveryDayUseCase(
        agent_repository=agent_repository,
        warehouse_repository=warehouse_repository,
        package_repository=package_repository,
    )
