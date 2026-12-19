# HyperNews Portal

[![Tests](https://github.com/vladsu-dev/hypernews-portal/actions/workflows/tests.yml/badge.svg)](https://github.com/vladsu-dev/hypernews-portal/actions/workflows/tests.yml)

Веб-портал новостей на Django: лента с группировкой по датам, поиск по заголовкам, просмотр и публикация новостей. Данные хранятся в JSON-файле, как в учебном проекте, — отдельная СУБД не требуется.

Проект выполнен в рамках курса **Python Developer** на [Hyperskill](https://hyperskill.org/) (проект *HyperNews Portal*).

## Возможности

- **Главная страница** `/news/` — новости, сгруппированные по дате, сначала свежие; заголовки ссылаются на статьи;
- **Поиск** `GET /news/?q=...` — регистронезависимый поиск по заголовку;
- **Статья** `/news/<link>/` — заголовок, дата и текст; для несуществующего id возвращается 404;
- **Создание новости** `/news/create/` — форма с CSRF-защитой; новой записи присваивается `link = max(link) + 1` и текущее время;
- **Редиректы** `/` → `/news/`, `/news` → `/news/`.

## Запуск

Нужен Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate         # нужна для служебных таблиц Django
python manage.py runserver
```

Откройте [http://127.0.0.1:8000/news/](http://127.0.0.1:8000/news/). В репозитории уже лежит демонстрационный `hypernews/news.json` с четырьмя новостями.

Путь к файлу данных можно переопределить переменной окружения `NEWS_JSON_PATH`. Другие переменные: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`.

## Устройство данных

`hypernews/news.json` — список объектов:

```json
{
  "created": "2020-02-22 16:40:00",
  "text": "A new star appeared in the sky.",
  "title": "A star is born",
  "link": 9234732
}
```

Новая запись дописывается в конец файла. Формат даты — `YYYY-MM-DD HH:MM:SS`. Для продакшена такую схему стоило бы заменить на базу данных и модель Django, но для учебного проекта важна сама работа с JSON и настройками.

## Структура

```text
hypernews-portal/
├── manage.py
├── hypernews/            # settings.py, urls.py, news.json
└── news/
    ├── views.py          # news_list, article, create_news
    ├── urls.py
    ├── templates/news/   # main.html, article.html, create.html, coming_soon.html
    └── tests.py          # 5 тестов
```

## Тесты

```bash
python manage.py check
python manage.py test
```

Тесты работают с временной копией JSON-файла (`override_settings(NEWS_JSON_PATH=...)`), поэтому не портят демо-данные. Проверяются сортировка и поиск, просмотр статьи и 404, создание новости с увеличением `link`, редиректы.

## Чему научился

- читать настройки проекта через `settings` и `override_settings` в тестах;
- группировать записи по дате через `itertools.groupby`;
- обрабатывать GET- и POST-запросы, CSRF и редиректы;
- работать с JSON как с простым хранилищем и безопасно проверять входные данные.

> После выполнения задания на Hyperskill файл `news.json` был приведён к виду, пригодному для локального демо.

## Лицензия

[MIT](LICENSE) © 2026 Vladislav Subarev.
