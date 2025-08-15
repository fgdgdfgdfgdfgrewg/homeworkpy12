from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, List, Dict, Any


class VacanciesStorage(ABC):
    """Абстракция хранилища вакансий.

    Позволяет подменить реализацию (JSON, CSV, БД), соблюдая OCP.
    """

    @abstractmethod
    def add_vacancies(self, rows: Iterable[Dict[str, Any]]) -> int:
        """Добавить пачку вакансий. Возвращает количество добавленных (без дублей)."""
        raise NotImplementedError

    @abstractmethod
    def read(self) -> List[Dict[str, Any]]:
        """Прочитать все записи (как словари)."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, predicate: callable | None = None) -> int:
        """Удалить записи по критерию. Если predicate=None — очистить файл. Возвращает количество удалённых."""
        raise NotImplementedError
