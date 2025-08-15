from __future__ import annotations

from typing import Iterable, List
from ..models.vacancy import Vacancy


def filter_by_keywords(vacancies: Iterable[Vacancy], keywords: list[str]) -> list[Vacancy]:
    """Возвращает вакансии, где ключевые слова встречаются в описании (requirement/responsibility)."""
    if not keywords:
        return list(vacancies)
    keys = [k.lower() for k in keywords]
    result: list[Vacancy] = []
    for v in vacancies:
        text = f"{v.title} {v.requirement} {v.responsibility}".lower()
        if all(k in text for k in keys):
            result.append(v)
    return result


def filter_by_salary_range(vacancies: Iterable[Vacancy], range_str: str) -> list[Vacancy]:
    """Фильтр по диапазону зарплаты в виде строки: "100000-150000"."""
    if not range_str:
        return list(vacancies)
    parts = [p.strip().replace(" ", "") for p in range_str.replace("–", "-").split("-")]
    lo = int(parts[0]) if parts and parts[0].isdigit() else 0
    hi = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 10**12

    def in_range(v: Vacancy) -> bool:
        avg = (v.salary_from or 0 + (v.salary_to or (v.salary_from or 0))) // 2 if (v.salary_from or v.salary_to) else 0
        return lo <= avg <= hi

    return [v for v in vacancies if in_range(v)]


def sort_by_salary_desc(vacancies: Iterable[Vacancy]) -> list[Vacancy]:
    return sorted(vacancies, key=lambda v: (v.salary_from or 0, v.salary_to or 0), reverse=True)


def top_n(vacancies: Iterable[Vacancy], n: int) -> list[Vacancy]:
    return list(sort_by_salary_desc(vacancies))[:max(0, n)]
