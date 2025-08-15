import json
import os
import pytest

from src.models.vacancy import Vacancy
from src.utils.filters import filter_by_keywords, filter_by_salary_range, sort_by_salary_desc, top_n
from src.storage.json_saver import JSONSaver


@pytest.fixture
def sample_items():
    return [
        {
            "id": "1",
            "name": "Python Developer",
            "alternate_url": "https://hh.ru/vacancy/1",
            "area": {"name": "Москва"},
            "salary": {"from": 100000, "to": 200000, "currency": "RUR"},
            "snippet": {"requirement": "Python, Django", "responsibility": "Поддержка и разработка"},
        },
        {
            "id": "2",
            "name": "Data Analyst",
            "alternate_url": "https://hh.ru/vacancy/2",
            "area": {"name": "Санкт-Петербург"},
            "salary": {"from": 0, "to": 150000, "currency": "RUR"},
            "snippet": {"requirement": "SQL", "responsibility": "Аналитика данных"},
        },
        {
            "id": "3",
            "name": "QA Engineer",
            "alternate_url": "https://hh.ru/vacancy/3",
            "area": {"name": "Екатеринбург"},
            "salary": None,
            "snippet": {"requirement": "Тестирование", "responsibility": "Ручное тестирование"},
        },
    ]


def test_vacancy_cast(sample_items):
    vacs = Vacancy.cast_to_object_list(sample_items)
    assert len(vacs) == 3
    assert vacs[0].title == "Python Developer"
    assert vacs[2].salary_from == 0 and vacs[2].salary_to == 0


def test_filters(sample_items, tmp_path):
    vacs = Vacancy.cast_to_object_list(sample_items)
    assert len(filter_by_keywords(vacs, ["Python"])) == 1
    assert len(filter_by_salary_range(vacs, "90000-160000")) == 2
    assert top_n(sort_by_salary_desc(vacs), 2)[0].title in {"Python Developer", "Data Analyst"}


def test_json_saver(tmp_path, sample_items):
    fname = tmp_path / "v.json"
    saver = JSONSaver(str(fname))
    assert saver.add_vacancies(sample_items) == 3
    # add duplicates
    assert saver.add_vacancies(sample_items[:2]) == 0
    data = saver.read()
    assert len(data) == 3
    removed = saver.delete(lambda r: r["id"] == "2")
    assert removed == 1
    assert len(saver.read()) == 2
