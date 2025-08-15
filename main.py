from __future__ import annotations

import json
import os
from typing import List

from src.api.hh import HeadHunterAPI
from src.models.vacancy import Vacancy
from src.storage.json_saver import JSONSaver
from src.utils.filters import (
    filter_by_keywords,
    filter_by_salary_range,
    sort_by_salary_desc,
    top_n,
)


DEFAULT_STORE = os.path.join(os.path.dirname(__file__), "data", "vacancies.json")
SAMPLE_DATA = os.path.join(os.path.dirname(__file__), "sample_data.json")


def print_human(vacancies: List[Vacancy]) -> None:
    if not vacancies:
        print("Вакансии не найдены.")
        return
    for i, v in enumerate(vacancies, 1):
        sal = "З/п не указана"
        if v.salary_from or v.salary_to:
            sal = f"{v.salary_from or ''} - {v.salary_to or ''} {v.currency}".strip()
        print(f"{i}. {v.title} — {v.area} — {sal}\n   {v.url}")
    print(f"\nВсего: {len(vacancies)}\n")


def fetch_and_save(query: str, per_page: int, pages: int, store_path: str = DEFAULT_STORE) -> int:
    api = HeadHunterAPI()
    saver = JSONSaver(store_path)
    try:
        items = api.get_vacancies(query, per_page=per_page, pages=pages)
        added = saver.add_vacancies(items)
        print(f"Сохранено записей в {store_path}: {added}")
        return added
    except Exception as e:
        print(f"[!] Не удалось получить данные из hh.ru: {e}")
        # Фолбэк на локальный sample_data.json
        if os.path.exists(SAMPLE_DATA):
            print(f"Использую локальный файл {SAMPLE_DATA}")
            with open(SAMPLE_DATA, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "items" in data:
                items = data["items"]
            else:
                items = data
            added = saver.add_vacancies(items)
            print(f"Сохранено из sample: {added}")
            return added
        else:
            print("Локального sample_data.json нет. Нечего сохранять.")
            return 0


def user_interaction() -> None:
    print("=== HH.ru вакансии — консольный интерфейс ===")
    print("Подсказка: данные сохраняются в data/vacancies.json\n")

    store_path = DEFAULT_STORE
    os.makedirs(os.path.dirname(store_path), exist_ok=True)

    # 1) Получение вакансий
    query = input("Введите поисковый запрос: ").strip()
    if not query:
        print("Пустой запрос — выхожу.")
        return
    try:
        per_page = int(input("Сколько вакансий на странице (1-100, по умолчанию 50): ").strip() or "50")
        pages = int(input("Сколько страниц загрузить (по умолчанию 1): ").strip() or "1")
    except ValueError:
        print("Некорректное число. Использую значения по умолчанию (50 / 1).")
        per_page, pages = 50, 1

    fetch_and_save(query, per_page, pages, store_path)

    # 2) Фильтры и вывод
    try:
        top_n_str = input("Введите количество вакансий для вывода в топ N (или пусто): ").strip()
        top_count = int(top_n_str) if top_n_str else 0
    except ValueError:
        top_count = 0

    filter_words = input("Введите ключевые слова для фильтрации (через пробел): ").split()
    salary_range = input("Введите диапазон зарплат (например 100000-150000, можно пусто): ").strip()

    # Загрузка из файла и применение фильтров
    data = JSONSaver(store_path).read()
    vacs = Vacancy.cast_to_object_list(data)

    vacs = filter_by_keywords(vacs, filter_words)
    if salary_range:
        vacs = filter_by_salary_range(vacs, salary_range)

    vacs = sort_by_salary_desc(vacs)
    if top_count > 0:
        vacs = top_n(vacs, top_count)

    print_human(vacs)


if __name__ == "__main__":
    user_interaction()
