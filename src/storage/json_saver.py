from __future__ import annotations

import json
import os
from typing import Iterable, List, Dict, Any, Set

from .base import VacanciesStorage


class JSONSaver(VacanciesStorage):
    """Хранилище JSON: дозапись без дублей по id."""

    __slots__ = ("__filename",)

    def __init__(self, filename: str = "vacancies.json") -> None:
        self.__filename = filename
        if not os.path.exists(self.__filename):
            with open(self.__filename, "w", encoding="utf-8") as f:
                json.dump({"items": []}, f, ensure_ascii=False, indent=2)

    def _load(self) -> List[Dict[str, Any]]:
        with open(self.__filename, "r", encoding="utf-8") as f:
            data = json.load(f)
            return list(data.get("items", []))

    def _dump(self, items: List[Dict[str, Any]]) -> None:
        with open(self.__filename, "w", encoding="utf-8") as f:
            json.dump({"items": items}, f, ensure_ascii=False, indent=2)

    def add_vacancies(self, rows: Iterable[Dict[str, Any]]) -> int:
        items = self._load()
        seen: Set[str] = {str(x.get("id")) for x in items}
        added = 0
        for r in rows:
            rid = str(r.get("id"))
            if rid and rid not in seen:
                items.append(r)
                seen.add(rid)
                added += 1
        self._dump(items)
        return added

    def read(self) -> List[Dict[str, Any]]:
        return self._load()

    def delete(self, predicate: callable | None = None) -> int:
        items = self._load()
        if predicate is None:
            removed = len(items)
            self._dump([])
            return removed
        kept = [x for x in items if not predicate(x)]
        removed = len(items) - len(kept)
        self._dump(kept)
        return removed
