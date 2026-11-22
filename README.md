# 📚 Library App

> Full-stack приложение для учёта личной библиотеки. FastAPI + SQLAlchemy 2.x + PostgreSQL на бекенде, React + Vite на фронте. Строгая трёхслойная архитектура, тесты, линтер, Docker.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230?logo=ruff&logoColor=white)](https://docs.astral.sh/ruff/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](#лицензия)

---

## ✨ Возможности

- 📖 **CRUD по книгам** — список, просмотр, создание, полное обновление, удаление
- 🔍 **Поиск** по названию и автору — регистронезависимый, с экранированием LIKE-wildcards
- 🏷️ **Фильтр по статусу** — `want` / `reading` / `read`, комбинируется с поиском
- ✅ **Строгая валидация** — Pydantic-схемы + CHECK-констрейнты в БД
- 🧱 **Трёхслойная архитектура** — API → Service → Repository, без протечек
- 🧪 **Тесты** — unit для схем, интеграционные для репозитория, сервиса и API
- 🧹 **Линтер + форматтер** — `ruff` с автофиксами и единым стилем
- 🗃️ **Alembic-миграции** — версионирование схемы БД
- 🐳 **Docker full-stack** — `docker compose up` поднимает всё: Postgres, API, фронт за nginx
- 🎨 **React-фронт** — Vite, карточки книг, фильтры, модалка редактирования

---

## 🏗️ Архитектура

```
┌──────────────────────────────────────────────────────┐
│                    Browser (React)                    │
└───────────────────────┬──────────────────────────────┘
                        │  /api/*  (nginx reverse proxy)
                        ▼
┌──────────────────────────────────────────────────────┐
│                    Nginx                              │
│  ── отдаёт собранный React из /usr/share/nginx/html   │
│  ── проксирует /api → backend:8000                    │
└───────────────────────┬──────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────┐
│  API layer  (app/api/)                                │
│  ── parsing, validation via Pydantic                  │
│  ── response serialization (response_model)           │
│  ── exception → HTTP mapping                          │
└───────────────────────┬──────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────┐
│  Service layer  (app/service/)                        │
│  ── business rules, normalization                     │
│  ── transaction management (commit / refresh)         │
│  ── domain exceptions (BookNotFound)                  │
└───────────────────────┬──────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────┐
│  Repository layer  (app/repository/)                  │
│  ── SQL queries via SQLAlchemy ORM                    │
│  ── no commit, no business logic                      │
└───────────────────────┬──────────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────────┐
│                    PostgreSQL 16                      │
└──────────────────────────────────────────────────────┘
```

### Правила слоёв

| Слой         | Может импортировать                                         | Запрещено                                   |
| ------------ | ----------------------------------------------------------- | ------------------------------------------- |
| `api`        | `schemas`, `service`, `core.exceptions`, `fastapi`          | `models`, `session.commit()`                |
| `service`    | `repository`, `models`, `schemas` (вход), `core.exceptions` | `fastapi`, `schemas.BookResponseModel`      |
| `repository` | `models`, `sqlalchemy`                                      | `schemas`, `service`, `commit` / `rollback` |

Соблюдение проверяется на код-ревью. PR, где `api` лезет в БД или репозиторий коммитит транзакцию, будет отклонён.

---

## 🛠️ Стек

| Категория          | Технология                                        |
| ------------------ | ------------------------------------------------- |
| Backend язык       | Python 3.11+                                      |
| Web-фреймворк      | FastAPI                                           |
| ASGI-сервер        | Uvicorn                                           |
| ORM                | SQLAlchemy 2.x (sync)                             |
| Драйвер БД         | psycopg v3                                        |
| Миграции           | Alembic                                           |
| Валидация          | Pydantic v2                                       |
| Конфиг             | pydantic-settings + `.env`                        |
| Линтер / форматтер | **ruff**                                          |
| Тесты              | pytest + TestClient                               |
| БД                 | PostgreSQL 16                                     |
| Frontend           | React 18 + Vite                                   |
| Прод-фронт         | nginx (раздаёт `dist/` + reverse proxy на бекенд) |
| Контейнеризация    | Docker + Docker Compose                           |

---

## 📁 Структура проекта

```
library-app/
├── docker-compose.yml            # postgres + backend + frontend
├── .env.example                  # переменные для compose
├── README.md
│
├── library-app-backend/
│   ├── Dockerfile                # multi-stage: builder → runtime
│   ├── .dockerignore
│   ├── app/
│   │   ├── main.py               # FastAPI app, routers, exception handlers
│   │   ├── api/
│   │   │   ├── deps.py           # get_db, get_book_service
│   │   │   └── v1/books.py       # REST endpoints
│   │   ├── core/
│   │   │   ├── config.py         # Settings (pydantic-settings)
│   │   │   ├── database.py       # engine, SessionLocal, Base
│   │   │   └── exceptions.py     # BookNotFound, DomainError
│   │   ├── models/book.py        # BookORM
│   │   ├── schemas/book.py       # BookCreate / Update / Response
│   │   ├── repository/book.py    # BookRepository
│   │   └── service/book.py       # BookService
│   ├── migrations/               # Alembic
│   ├── tests/
│   │   ├── conftest.py           # engine, db_session, client, repo, service
│   │   ├── test_schemas.py
│   │   ├── test_repository.py
│   │   ├── test_service.py
│   │   └── test_api.py
│   ├── alembic.ini
│   ├── pyproject.toml            # зависимости + конфиг ruff
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
│
└── library-app-frontend/
    ├── Dockerfile                # multi-stage: build → nginx
    ├── nginx.conf                # раздача dist + proxy /api
    ├── .dockerignore
    ├── vite.config.js
    ├── package.json
    ├── index.html
    └── src/
        ├── App.jsx
        ├── api.js
        ├── components/
        └── hooks/
```

---

## 🚀 Быстрый старт

### Вариант A — всё в Docker (рекомендую)

```bash
git clone https://github.com/your-username/library-app.git
cd library-app
cp .env.example .env
docker compose up --build
```

- Фронт: <http://localhost>
- API: <http://localhost/api/books>
- Swagger: <http://localhost/docs>
- Healthcheck: <http://localhost/health>

Миграции применяются автоматически при старте бекенда (`alembic upgrade head` в `command:` compose).

Остановить:

```bash
docker compose down            # данные в pgdata сохранятся
docker compose down -v         # удалит и БД
```

### Вариант B — локальная разработка (backend / frontend на хосте)

#### 1. Поднять только PostgreSQL

```bash
docker compose up -d db
```

БД `library` на `localhost:5432`, юзер/пароль `postgres/postgres`.

#### 2. Backend

```bash
cd library-app-backend
python -m venv .venv
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows

pip install -r requirements.txt
pip install -r requirements-dev.txt

cp .env.example .env               # DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/library
alembic upgrade head
uvicorn app.main:app --reload --port 3000
```

#### 3. Frontend

```bash
cd library-app-frontend
npm install
npm run dev
```

Открой <http://localhost:5173>. Vite проксирует `/api` на `http://localhost:3000` (см. `vite.config.js`).

---

## 🔌 API

Base URL (dev): `http://localhost:3000/api`
Base URL (Docker): `http://localhost/api`

| Метод    | Путь          | Описание                     | Успех | Ошибки              |
| -------- | ------------- | ---------------------------- | ----- | ------------------- |
| `GET`    | `/books`      | Список книг (фильтр + поиск) | `200` | `400`, `500`        |
| `GET`    | `/books/{id}` | Одна книга                   | `200` | `400`, `404`, `500` |
| `POST`   | `/books`      | Создать                      | `201` | `400`, `500`        |
| `PUT`    | `/books/{id}` | Полностью обновить           | `200` | `400`, `404`, `500` |
| `DELETE` | `/books/{id}` | Удалить                      | `204` | `400`, `404`, `500` |

### Query-параметры для `GET /books`

| Параметр | Тип                           | Описание                                         |
| -------- | ----------------------------- | ------------------------------------------------ |
| `status` | `want` \| `reading` \| `read` | Фильтр по статусу                                |
| `search` | string (≤200)                 | Регистронезависимый поиск по `title` OR `author` |

Оба опциональны, комбинируются через AND.

### Модель книги

```json
{
  "id": 1,
  "title": "Мастер и Маргарита",
  "author": "Михаил Булгаков",
  "year": 1967,
  "status": "read",
  "rating": 5,
  "notes": "Перечитать через год",
  "created_at": "2025-01-15T10:00:00+00:00",
  "updated_at": "2025-01-15T10:00:00+00:00"
}
```

### Валидация

| Поле     | Правила                                            |
| -------- | -------------------------------------------------- |
| `title`  | Обязательно, `1..200` после `trim`                 |
| `author` | Обязательно, `1..200` после `trim`                 |
| `year`   | Опционально, `0..2100` или `null`                  |
| `status` | `want` \| `reading` \| `read`, по умолчанию `want` |
| `rating` | Опционально, `1..5` или `null`                     |
| `notes`  | Опционально, `≤2000`, пустая строка → `null`       |

### Семантика `PUT`

`PUT` — **полное обновление**. Опущенные опциональные поля сбрасываются в `null`, опущенный `status` → `'want'`. Частичное обновление — отдельный `PATCH` в roadmap.

### Формат ошибок

Все `4xx` и `5xx` возвращают JSON:

```json
{ "error": "Book with id=42 not found" }
```

Единый формат для любого типа ошибки — validation, not found, internal.

---

## 🧪 Примеры запросов

### Создать книгу

```bash
curl -X POST http://localhost:3000/api/books \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Мастер и Маргарита",
    "author": "Михаил Булгаков",
    "year": 1967,
    "status": "read",
    "rating": 5,
    "notes": "Перечитать через год"
  }'
```

### Список с фильтром и поиском

```bash
curl "http://localhost:3000/api/books?status=read&search=булг"
```

### Обновить

```bash
curl -X PUT http://localhost:3000/api/books/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Мастер и Маргарита",
    "author": "Михаил Булгаков",
    "year": 1967,
    "status": "reading",
    "rating": 5,
    "notes": "В процессе перечитывания"
  }'
```

### Удалить

```bash
curl -X DELETE http://localhost:3000/api/books/1 -i
# HTTP/1.1 204 No Content
```

---

## 🧬 Схема БД

```sql
CREATE TABLE books (
    id         SERIAL PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    author     VARCHAR(200) NOT NULL,
    year       INTEGER CHECK (year BETWEEN 0 AND 2100),
    status     VARCHAR(16) NOT NULL DEFAULT 'want'
               CHECK (status IN ('want', 'reading', 'read')),
    rating     INTEGER CHECK (rating BETWEEN 1 AND 5),
    notes      TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX books_status_idx       ON books (status);
CREATE INDEX books_title_author_idx ON books (lower(title), lower(author));
```

`CHECK`-констрейнты — вторая линия защиты после Pydantic. Даже прямой `INSERT` через psql не запишет `rating=7` или `status='foo'`.

---

## 🧪 Тесты

### Подготовка

Отдельная БД для тестов:

```bash
docker exec -it library-db createdb -U postgres library_test
```

`conftest.py` сам подставляет `library_test` и делает страховочную проверку: если в `settings.db_name` нет `test`, тесты не запустятся.

### Запуск

```bash
pytest -v                                    # всё, подробно
pytest tests/test_api.py -v                  # только API
pytest -k "search or filter"                 # по именам
pytest -x                                    # стоп на первом падении
pytest --cov=app --cov-report=term-missing   # покрытие
```

### Покрытие

| Файл                 | Что тестирует                                              |
| -------------------- | ---------------------------------------------------------- |
| `test_schemas.py`    | Validators, диапазоны, trim, extra-ignore                  |
| `test_repository.py` | Фильтры, LIKE-экранирование, get_by_id, add, delete        |
| `test_service.py`    | BookNotFound, updated_at, нормализация search              |
| `test_api.py`        | Коды ответов, формат ошибок, Path validation, invalid JSON |

**Изоляция:** `db_session` открывает транзакцию, тест в ней работает, в конце — `rollback`. Каждый тест видит пустую БД, даже если сервис вызвал `commit` (коммит идёт на сессию, не на транзакцию теста).

---

## 🧹 Линтер и форматирование

Проект использует `ruff` — единый инструмент вместо `flake8` + `isort` + `black`.

```bash
ruff check .              # проверить
ruff check . --fix        # автофиксы
ruff format .             # форматирование
```

Конфиг — в `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]
```

**Перед коммитом** прогоняй `ruff check . && ruff format . && pytest -v`. В CI будет то же самое.

---

## 🐳 Docker

### Сервисы в `docker-compose.yml`

| Сервис     | Образ / сборка                    | Порт                 | Роль                  |
| ---------- | --------------------------------- | -------------------- | --------------------- |
| `db`       | `postgres:16-alpine`              | `5432` (опционально) | База данных           |
| `backend`  | `library-app-backend/Dockerfile`  | `8000` → `3000`      | FastAPI под uvicorn   |
| `frontend` | `library-app-frontend/Dockerfile` | `5173`/`80` → `80`   | nginx + React `dist/` |

### Backend Dockerfile (multi-stage)

```
builder:  python:3.12-slim → pip install в /install
runtime:  python:3.12-slim → копирует /install, .env, app/
CMD:      uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Multi-stage держит образ маленьким: компиляторы и кэш pip не попадают в финальный слой.

### Frontend Dockerfile (multi-stage)

```
build:  node:20-alpine → npm ci && npm run build → /app/dist
serve:  nginx:alpine   → копирует dist + nginx.conf
```

`nginx.conf` проксирует `/api` на `http://backend:8000` — фронт и API живут на одном origin, **CORS не нужен**.

### Первый запуск с нуля

```bash
docker compose down -v            # снести volume, если что-то осталось
docker compose up --build
```

`depends_on: condition: service_healthy` гарантирует, что бекенд стартует после того, как Postgres реально готов принимать соединения (healthcheck `pg_isready`).

Миграции применяются автоматически:

```yaml
command: >
  sh -c "alembic upgrade head &&
         uvicorn app.main:app --host 0.0.0.0 --port 8000"
```

### Проверить, что всё живо

```bash
docker compose ps                          # все сервисы running, db — healthy
docker compose logs -f backend             # логи uvicorn
curl http://localhost/api/books            # API через nginx
```

---

## ⚙️ Переменные окружения

### Backend (`library-app-backend/.env`)

| Переменная     | Обязательна | Пример                                                          |
| -------------- | ----------- | --------------------------------------------------------------- |
| `DATABASE_URL` | ✅          | `postgresql+psycopg://postgres:postgres@localhost:5432/library` |
| `API_PREFIX`   | ❌          | `/api` (по умолчанию)                                           |
| `LOG_LEVEL`    | ❌          | `INFO`                                                          |

### Compose (корневой `.env`)

| Переменная          | По умолчанию |
| ------------------- | ------------ |
| `POSTGRES_USER`     | `postgres`   |
| `POSTGRES_PASSWORD` | `postgres`   |
| `POSTGRES_DB`       | `library`    |

`backend` в compose получает `DATABASE_URL=postgresql+psycopg://postgres:postgres@db:5432/library` — хост `db`, не `localhost`, потому что внутри compose-сети сервисы обращаются друг к другу по имени.

---

## 🗺️ Roadmap

- [x] CRUD по книгам
- [x] Поиск и фильтр
- [x] Pydantic-валидация + CHECK-констрейнты
- [x] Трёхслойная архитектура
- [x] Alembic + Docker Compose для Postgres
- [x] Тесты (unit + integration)
- [x] **Линтер `ruff` + форматтер**
- [x] **Docker full-stack (backend + frontend + nginx + db)**
- [ ] CI (GitHub Actions)
- [ ] Пагинация (`?limit=&offset=`)
- [ ] Сортировка (`?sort=&order=`)
- [ ] PATCH (частичное обновление)
- [ ] Деплой (Fly.io / VPS)

---

## 🤝 Contributing

Проект учебный, но PR'ы приветствуются. Перед пушем:

```bash
ruff check . --fix
ruff format .
pytest -v
```

**Правила слоёв** (раздел «Архитектура») — обязательны. PR, где:

- `api` лезет в `session` или `models`
- `service` импортирует `fastapi`
- `repository` коммитит транзакцию
- нет теста на новую логику

— будет отклонён.

---
