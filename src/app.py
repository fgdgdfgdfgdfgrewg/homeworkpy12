from __future__ import annotations

from typing import List
import json
import typer
from rich.table import Table
from rich.console import Console

from .api.hh import HeadHunterAPI
from .models.vacancy import Vacancy
from .storage.json_saver import JSONSaver
from .utils.filters import filter_by_keywords, filter_by_salary_range, sort_by_salary_desc, top_n

app = typer.Typer(add_completion=False)
console = Console()


def _print_vacancies(vacancies: List[Vacancy]) -> None:
    table = Table(title=f"Найдено вакансий: {len(vacancies)}")
    table.add_column("Название", style="bold")
    table.add_column("Город")
    table.add_column("Зарплата")
    table.add_column("Ссылка")
    for v in vacancies:
        sal = "З/п не указана"
        if v.salary_from or v.salary_to:
            sal = f"{v.salary_from or ''} - {v.salary_to or ''} {v.currency}".strip()
        table.add_row(v.title, v.area, sal, v.url)
    console.print(table)


@app.command()
def search(
    query: str = typer.Option(..., "--query", "-q", help="Поисковый запрос (text)"),
    per_page: int = typer.Option(50, "--per-page", help="Размер страницы (1-100)"),
    pages: int = typer.Option(1, "--pages", help="Количество страниц"),
    save_to: str = typer.Option("vacancies.json", "--save-to", help="Файл для сохранения"),
):
    """Ищет вакансии на hh.ru и сохраняет в JSON без дублей."""
    api = HeadHunterAPI()
    items = api.get_vacancies(query, per_page=per_page, pages=pages)
    saver = JSONSaver(save_to)
    added = saver.add_vacancies(items)
    typer.echo(f"Сохранено записей: {added}")


@app.command()
def list_(
    source: str = typer.Option("vacancies.json", "--source", help="Файл JSON"),
    keywords: str = typer.Option("", "--keywords", help="Ключевые слова через пробел"),
    salary: str = typer.Option("", "--salary", help="Диапазон зарплаты, напр. 100000-150000"),
    top: int = typer.Option(0, "--top", help="Вывести топ N по зарплате"),
):
    """Читает вакансии из файла и выводит с фильтрами."""
    data = JSONSaver(source).read()
    vacs = Vacancy.cast_to_object_list(data)
    vacs = filter_by_keywords(vacs, keywords.split() if keywords else [])
    if salary:
        vacs = filter_by_salary_range(vacs, salary)
    if top > 0:
        vacs = top_n(vacs, top)
    else:
        vacs = sort_by_salary_desc(vacs)
    _print_vacancies(vacs)


@app.command()
def delete(
    source: str = typer.Option("vacancies.json", "--source", help="Файл JSON"),
    keyword: str = typer.Option("", "--keyword", help="Удалить вакансии, содержащие слово в заголовке"),
    all_: bool = typer.Option(False, "--all", help="Очистить файл целиком"),
):
    """Удаляет вакансии из файла по критерию или очищает файл целиком."""
    saver = JSONSaver(source)
    if all_:
        removed = saver.delete(None)
    else:
        removed = saver.delete(lambda row: keyword.lower() in (row.get("name", "").lower()))
    typer.echo(f"Удалено записей: {removed}")


def main():
    app()


if __name__ == "__main__":
    main()
