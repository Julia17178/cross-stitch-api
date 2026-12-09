"""Floss service interface and in-memory implementation."""

from abc import ABC, abstractmethod
from app.core.exceptions import DataConflictError, ResourceNotFoundError
from app.schemas.schemas import FlossCreate, FlossUpdate


class FlossServiceABC(ABC):
    @abstractmethod
    def get_all(self) -> list[dict]:
        pass

    @abstractmethod
    def get_by_id(self, floss_id: int) -> dict | None:
        pass

    @abstractmethod
    def create(self, floss_data: FlossCreate) -> dict:
        pass

    @abstractmethod
    def update(self, floss_id: int, floss_data: FlossUpdate) -> dict:
        pass


class InMemoryFlossService(FlossServiceABC):
    def __init__(self) -> None:
        self._floss: dict[int, dict] = {}
        self._id_counter: int = 1

    def get_all(self) -> list[dict]:
        return list(self._floss.values())

    def get_by_id(self, floss_id: int) -> dict | None:
        return self._floss.get(floss_id)

    def create(self, floss_data: FlossCreate) -> dict:
        for item in self._floss.values():
            if item["dmc_code"].lower() == floss_data.dmc_code.lower():
                raise DataConflictError(
                    f"{floss_data.dmc_code} is already in your stash. Use PUT /floss/{item['id']} to update thread."
                )

        new_floss = floss_data.model_dump()
        new_floss["id"] = self._id_counter
        self._floss[self._id_counter] = new_floss
        self._id_counter += 1
        return new_floss

    def update(self, floss_id: int, floss_data: FlossUpdate) -> dict:
        if floss_id not in self._floss:
            raise ResourceNotFoundError(f"Floss entry with ID {floss_id} was not found.")

        for existing_id, item in self._floss.items():
            if existing_id != floss_id and item["dmc_code"].lower() == floss_data.dmc_code.lower():
                raise DataConflictError(
                    f"Another stash entry already uses DMC code {floss_data.dmc_code}."
                )

        updated_floss = floss_data.model_dump()
        updated_floss["id"] = floss_id
        self._floss[floss_id] = updated_floss
        return updated_floss
