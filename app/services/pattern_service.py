"""Pattern service interface and in-memory implementation."""

from abc import ABC, abstractmethod
from app.core.exceptions import DataConflictError, ResourceNotFoundError
from app.schemas.schemas import PatternCreate, PatternUpdate
from app.services.floss_service import FlossServiceABC


class PatternServiceABC(ABC):
    @abstractmethod
    def get_all(self) -> list[dict]:
        pass

    @abstractmethod
    def get_by_id(self, pattern_id: int) -> dict | None:
        pass

    @abstractmethod
    def create(self, pattern_data: PatternCreate) -> dict:
        pass

    @abstractmethod
    def update(self, pattern_id: int, pattern_data: PatternUpdate) -> dict:
        pass

    @abstractmethod
    def delete(self, pattern_id: int) -> None:
        pass

    @abstractmethod
    def get_shopping_list(self, pattern_id: int) -> dict:
        pass


class InMemoryPatternService(PatternServiceABC):
    def __init__(self, floss_service: FlossServiceABC) -> None:
        self.floss_service = floss_service
        self._patterns: dict[int, dict] = {}
        self._id_counter: int = 1

    def get_all(self) -> list[dict]:
        return list(self._patterns.values())

    def get_by_id(self, pattern_id: int) -> dict | None:
        return self._patterns.get(pattern_id)

    def create(self, pattern_data: PatternCreate) -> dict:
        for p in self._patterns.values():
            if (
                p["title"].lower() == pattern_data.title.lower()
                and p["designer"].lower() == pattern_data.designer.lower()
            ):
                raise DataConflictError(
                    "A pattern chart matching this title and designer is already registered."
                )

        new_pattern = pattern_data.model_dump()
        new_pattern["id"] = self._id_counter
        self._patterns[self._id_counter] = new_pattern
        self._id_counter += 1
        return new_pattern

    def update(self, pattern_id: int, pattern_data: PatternUpdate) -> dict:
        if pattern_id not in self._patterns:
            raise ResourceNotFoundError(f"Pattern with ID {pattern_id} was not found.")

        for existing_id, p in self._patterns.items():
            if (
                existing_id != pattern_id
                and p["title"].lower() == pattern_data.title.lower()
                and p["designer"].lower() == pattern_data.designer.lower()
            ):
                raise DataConflictError(
                    "Another pattern chart matching this title and designer already exists."
                )

        updated_pattern = pattern_data.model_dump()
        updated_pattern["id"] = pattern_id
        self._patterns[pattern_id] = updated_pattern
        return updated_pattern

    def delete(self, pattern_id: int) -> None:
        if pattern_id not in self._patterns:
            raise ResourceNotFoundError(f"Pattern with ID {pattern_id} was not found.")
        del self._patterns[pattern_id]

    def get_shopping_list(self, pattern_id: int) -> dict:
        pattern = self.get_by_id(pattern_id)
        if not pattern:
            raise ResourceNotFoundError(f"Pattern with ID {pattern_id} was not found.")

        in_stock = {
            item["dmc_code"].lower(): item["thread_owned"]
            for item in self.floss_service.get_all()
            if item["thread_owned"] > 0
        }

        already_have = []
        need_to_buy = []

        for color in pattern.get("colors", []):
            if color.lower() in in_stock:
                already_have.append(
                    {"dmc_code": color, "thread_left": in_stock[color.lower()]}
                )
            else:
                need_to_buy.append(color)

        return {
            "pattern_id": pattern_id,
            "title": pattern["title"],
            "ready_to_stitch": len(need_to_buy) == 0,
            "already_have": already_have,
            "need_to_buy": need_to_buy,
        }
