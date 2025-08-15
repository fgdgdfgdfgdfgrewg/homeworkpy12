from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Iterable


class VacanciesAPI(ABC):
    """Абстрактный клиент API сервиса вакансий.

    Требует реализации подключения и метода получения вакансий.
    Соблюдается SRP: класс отвечает только за сетевое взаимодействие.
    """

    @abstractmethod
    def _connect(self) -> None:
        """Проверить доступность базового URL (можно отправить ping-запрос).
        Должен возбуждать исключение при неуспехе.
        """
        raise NotImplementedError

    @abstractmethod
    def get_vacancies(self, keyword: str, *, per_page: int = 50, pages: int = 1) -> List[Dict[str, Any]]:
        """Получить вакансии по ключевому слову.
        Возвращает список словарей (как приходит из внешнего API).
        Параметры: text, per_page обязательны, pages — сколько страниц запрашивать.
        """
        raise NotImplementedError
