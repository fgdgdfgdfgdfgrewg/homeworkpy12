from __future__ import annotations

from typing import Any, Dict, List
import requests

from .base import VacanciesAPI


class HeadHunterAPI(VacanciesAPI):
    """Клиент API hh.ru.

    Инкапсулирует URL, заголовки и параметры запроса.
    Выполняет проверку соединения в приватном методе.
    """

    __slots__ = ("__base_url", "__headers", "__session")

    def __init__(self) -> None:
        self.__base_url: str = "https://api.hh.ru/vacancies"
        self.__headers: Dict[str, str] = {"User-Agent": "hh-integration-student/1.0"}
        self.__session = requests.Session()

    def __connect(self) -> None:
        """Приватная проверка соединения: HEAD к базовому URL."""
        resp = self.__session.head(self.__base_url, headers=self.__headers, timeout=10)
        if resp.status_code >= 400:
            raise ConnectionError(f"HeadHunter API is unavailable: {resp.status_code}")

    # соответствие абстрактному API: приватный коннект вызывается внутри публичного метода
    def _connect(self) -> None:
        self.__connect()

    def get_vacancies(self, keyword: str, *, per_page: int = 50, pages: int = 1) -> List[Dict[str, Any]]:
        self.__connect()
        params = {"text": keyword, "per_page": per_page, "page": 0}
        items: List[Dict[str, Any]] = []
        for p in range(max(1, pages)):
            params["page"] = p
            resp = self.__session.get(self.__base_url, headers=self.__headers, params=params, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            items.extend(data.get("items", []))
        return items
