from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from fastbox.domain.entities.agent import Agent
from fastbox.domain.entities.package import Package
from fastbox.domain.entities.warehouse import Warehouse


class AgentRepository(ABC):
    @abstractmethod
    def list_all(self) -> List[Agent]:
        raise NotImplementedError


class WarehouseRepository(ABC):
    @abstractmethod
    def list_all(self) -> List[Warehouse]:
        raise NotImplementedError


class PackageRepository(ABC):
    @abstractmethod
    def list_all(self) -> List[Package]:
        raise NotImplementedError
