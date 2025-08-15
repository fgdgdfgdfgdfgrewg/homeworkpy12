from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True, slots=True, order=False)
class Vacancy:
    """Модель вакансии с валидацией и сравнением по зарплате.

    Атрибуты (не меньше 4):
      - id: str
      - title: str
      - url: str
      - salary_from: int
      - salary_to: int
      - currency: str
      - requirement: str
      - responsibility: str
      - area: str
    """

    id: str
    title: str
    url: str
    salary_from: int
    salary_to: int
    currency: str
    requirement: str
    responsibility: str
    area: str

    # ---------- сравнение по зарплате ----------
    def _avg_salary(self) -> int:
        lo = self.salary_from or 0
        hi = self.salary_to or lo
        return (lo + hi) // 2 if hi else lo

    def __lt__(self, other: "Vacancy") -> bool:
        return self._avg_salary() < other._avg_salary()

    def __le__(self, other: "Vacancy") -> bool:
        return self._avg_salary() <= other._avg_salary()

    def __gt__(self, other: "Vacancy") -> bool:
        return self._avg_salary() > other._avg_salary()

    def __ge__(self, other: "Vacancy") -> bool:
        return self._avg_salary() >= other._avg_salary()

    # ---------- фабрика из ответа hh.ru ----------
    @staticmethod
    def from_hh(item: Dict[str, Any]) -> "Vacancy":
        # валидация и нормализация полей
        vid = str(item.get("id", "")) or "unknown"
        title = str(item.get("name") or "Без названия")
        url = str(item.get("alternate_url") or item.get("url") or "")
        area = (item.get("area") or {}).get("name") or "Не указан"
        s = item.get("salary") or {}
        salary_from = int(s.get("from") or 0)
        salary_to = int(s.get("to") or 0)
        currency = str(s.get("currency") or "RUR")
        snippet = item.get("snippet") or {}
        requirement = (snippet.get("requirement") or "").strip()
        responsibility = (snippet.get("responsibility") or "").strip()

        return Vacancy(
            id=vid,
            title=title,
            url=url,
            salary_from=salary_from,
            salary_to=salary_to,
            currency=currency,
            requirement=requirement,
            responsibility=responsibility,
            area=area,
        )

    @staticmethod
    def cast_to_object_list(items: list[dict]) -> list["Vacancy"]:
        return [Vacancy.from_hh(x) for x in items]
