# HH.ru Vacancies Integration (requests + OOP)

Готовый шаблон проекта для курсовой: интеграция с API hh.ru, сохранение вакансий в JSON и удобная фильтрация через консоль.

## Быстрый старт

```bash
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.app  # интерактивная консоль
```

Для офлайн-проверки положите пример ответа API в `sample_data.json` или используйте уже добавленный файл.

## Структура

- `src/api/base.py` — абстрактный класс API-клиента
- `src/api/hh.py` — реализация для hh.ru
- `src/models/vacancy.py` — модель вакансии с валидацией, сравнением и __slots__
- `src/storage/base.py` — абстрактный класс хранилища
- `src/storage/json_saver.py` — JSON-коннектор (без дублей, дозапись)
- `src/utils/filters.py` — вспомогательные функции
- `src/app.py` — точка входа (консоль на Typer)
- `tests/` — pytest-тесты (покрытие >70% для ключевых функций)

Все классы типизированы и документированы. Реализованы первые два принципа SOLID (SRP, OCP).
