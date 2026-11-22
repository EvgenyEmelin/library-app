# 📚 Library App

> Full-stack приложение для учёта личной библиотеки. FastAPI + SQLAlchemy 2.x + PostgreSQL на бекенде, React + Vite на фронте. Строгая трёхслойная архитектура, тесты, линтер, Docker.

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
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
- ✅ **Строгая валидация** — Pydantic v2 + CHECK-констрейнты в БД
- 🧱 **Трёхслойная архитектура** — API → Service → Repository, без протечек
- 🧪 **Тесты** — unit для схем, интеграционные для репозитория, сервиса и API
- 🧹 **Линтер + форматтер** — `ruff` с конфигом под проект
- 🗃️ **Alembic-миграции** — авто-накат при старте контейнера
- 🐳 **Docker full-stack** — `docker compose up` поднимает Postgres, API и фронт
- 🎨 **React-фронт** — Vite, карточки книг, фильтры, модалка редактирования

---

## 🏗️ Архитектура

```
┌───────────────────────────────────────────────────────┐
│                     Browser                            │
│  ── HTML/JS/CSS с nginx (:80)                          │
│  ── fetch /api/* → backend (:3000) напрямую через CORS │
└──────┬───────────────────────────────────┬────────────┘
       │ статика                           │ API (CORS)
       ▼                                   ▼
┌────────────────────┐         ┌────────────────────────┐
│  Nginx (frontend)  │         │  FastAPI (backend)     │
│  раздаёт dist/     │         │  :3000                 │
└────────────────────┘         └───────────┬────────────┘
                                           │
                                           ▼
                            ┌──────────────────────────────┐
                            │  API layer  (api/)            │
                            │  ── Pydantic validation        │
                            │  ── response_model             │
                            │  ── exception → HTTP           │
                            └──────────────┬────────────────┘
                                           │
                                           ▼
                            ┌──────────────────────────────┐
                            │  Service layer  (service/)     │
                            │  ── business rules             │
                            │  ── commit / refresh           │
                            │  ── domain exceptions          │
                            └──────────────┬────────────────┘
                                           │
                                           ▼
                            ┌──────────────────────────────┐
                            │  Repository layer  (repository/)│
                            │  ── SQL via SQLAlchemy ORM     │
                            │  ── no commit                  │
                            └──────────────┬────────────────┘
                                           │
                                           ▼
                            ┌──────────────────────────────┐
                            │  PostgreSQL 16 (db)            │
                            └──────────────────────────────┘
```

**Фронт и бекенд общаются напрямую** — фронт на `:80`, бекенд на `:3000`. CORS в `main.py` разрешает origin `http://localhost`, `http://localhost:5173` и т.д. Nginx не проксирует `/api` — он только раздаёт статику.

### Правила слоёв

| Слой         | Может импортировать                                         | Запрещено                                   |
| ------------ | ----------------------------------------------------------- | ------------------------------------------- |
| `api`        | `schemas`, `service`, `core.exceptions`, `fastapi`          | `models`, `session.commit()`                |
| `service`    | `repository`, `models`, `schemas` (вход), `core.exceptions` | `fastapi`, `schemas.BookResponseModel`      |
| `repository` | `models`, `sqlalchemy`                                      | `schemas`, `service`, `commit` / `rollback` |

---

## 🛠️ Стек

| Категория          | Технология                                      |
| ------------------ | ----------------------------------------------- |
| Backend язык       | Python 3.11                                     |
| Web-фреймворк      | FastAPI 0.128                                   |
| ASGI-сервер        | Uvicorn 0.40                                    |
| ORM                | SQLAlchemy 2.0 (sync)                           |
| Драйвер БД         | psycopg 3.3                                     |
| Миграции           | Alembic 1.20                                    |
| Валидация          | Pydantic 2.12 + pydantic-settings 2.12          |
| Конфиг             | `.env` через python-dotenv                      |
| Линтер / форматтер | `ruff` (line-length 100, правила `E`, `F`, `I`) |
| Тесты              | pytest 9.2 + httpx                              |
| БД                 | PostgreSQL 16                                   |
| Frontend           | React 18 + Vite                                 |
| Прод-фронт         | nginx:alpine                                    |
| Контейнеризация    | Docker + Docker Compose                         |

---

## 📁 Структура проекта

```
library-app/
├── docker-compose.yml            # postgres + backend + frontend
├── .gitignore
├── README.md
│
├── library-app-backend/
│   ├── main.py                   # FastAPI app, CORS, exception handlers
│   ├── api/
│   │   ├── deps.py               # get_db, get_book_service
│   │   └── v1/
│   │       └── books.py          # REST endpoints
│   ├── core/
│   │   ├── config.py             # Settings (pydantic-settings)
│   │   ├── exceptions.py         # BookNotFound, DomainError
│   │   └── utils.py
│   ├── db/
│   │   └── session.py            # engine, SessionLocal, get_db, Base
│   ├── models/
│   │   └── book.py               # BookORM
│   ├── schemas/
│   │   └── book.py               # BookCreate / Update / Response
│   ├── repository/
│   │   └── book.py               # BookRepository
│   ├── service/
│   │   └── book.py               # BookService
│   ├── migrations/
│   │   ├── versions/
│   │   │   └── bb24a4e1d198_fixed_04_11_2026.py
│   │   ├── env.py
│   │   └── script.py.mako
│   ├── tests/
│   │   ├── test_unit/
│   │   │   └── test_schemas.py
│   │   └── test_integrations/
│   │       ├── conftest.py       # engine, db_session, client, repo, service
│   │       ├── test_api.py
│   │       ├── test_repository.py
│   │       └── test_service.py
│   ├── alembic.ini
│   ├── pyproject.toml            # зависимости + конфиг ruff
│   ├── pytest.ini                # testpaths, .test.env
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore
│   └── .gitignore
│
└── library-app-frontend/
    ├── src/
    │   ├── components/
    │   │   ├── BookCard.jsx
    │   │   ├── BookFormModal.jsx
    │   │   ├── BookList.jsx
    │   │   └── Filters.jsx
    │   ├── hooks/
    │   │   └── useDebounced.js
    │   ├── api.js
    │   ├── App.jsx
    │   ├── constants.js
    │   ├── main.jsx
    │   └── styles.css
    ├── index.html
    ├── vite.config.js
    ├── package.json
    ├── package-lock.json
    ├── README.md
    ├── Dockerfile
    └── .dockerignore
```

**Импорты внутри бекенда плоские**, без `app.`-префикса: `from api.deps import ...`, `from service.book import ...`. `main.py` — точка входа в корне `library-app-backend/`.

---

## 🚀 Быстрый старт

### Вариант A — всё в Docker (рекомендую)

```bash
git clone https://github.com/EvgenyEmelin/library-app.git
cd library-app
docker compose up --build
```

- **Фронт:** <http://localhost>
- **API:** <http://localhost:3000/api/books>
- **Swagger:** <http://localhost:3000/docs>
- **ReDoc:** <http://localhost:3000/redoc>

Что происходит:

- `db` поднимает PostgreSQL 16 и на первом старте создаёт БД `library` и `library_test` (для тестов).
- `backend` ждёт `db` (healthcheck `pg_isready`), прогоняет `alembic upgrade head`, запускает `uvicorn main:app --port 3000`.
- `frontend` собирается `npm run build` с `VITE_API_URL=http://localhost:3000/api`, раздаётся nginx на `:80`.

Остановить:

```bash
docker compose down            # данные в pgdata сохранятся
docker compose down -v         # удалит и БД
```

### Вариант B — локальная разработка

#### 1. Поднять только PostgreSQL

```bash
docker compose up -d db
```

БД `library` и `library_test` на `localhost:5432`, юзер/пароль — из `.env` (`DB_USER` / `DB_PASSWORD`).

#### 2. Backend

```bash
cd library-app-backend
python -m venv .venv
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows

pip install -r requirements.txt

# .env уже в репозитории (см. раздел «Переменные окружения»), но проверь DB_HOST
# для локальной разработки DB_HOST должен быть localhost, не db
alembic upgrade head
uvicorn main:app --reload --port 3000
```

Заметь: `uvicorn main:app`, не `app.main:app`.

#### 3. Frontend

```bash
cd library-app-frontend
npm install
npm run dev
```

Открой <http://localhost:5173>. Vite проксирует `/api` на `http://localhost:3000` (см. `vite.config.js`).

---

## 🔌 API

**Base URL (Docker и localhost):** `http://localhost:3000/api`

| Метод    | Путь              | Описание                     | Успех | Ошибки              |
| -------- | ----------------- | ---------------------------- | ----- | ------------------- |
| `GET`    | `/api/books`      | Список книг (фильтр + поиск) | `200` | `400`, `500`        |
| `GET`    | `/api/books/{id}` | Одна книга                   | `200` | `400`, `404`, `500` |
| `POST`   | `/api/books`      | Создать                      | `201` | `400`, `500`        |
| `PUT`    | `/api/books/{id}` | Полностью обновить           | `200` | `400`, `404`, `500` |
| `DELETE` | `/api/books/{id}` | Удалить                      | `204` | `400`, `404`, `500` |

### Query-параметры для `GET /api/books`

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

Все ошибки возвращаются в едином формате:

```json
{ "error": "Book with id=42 not found" }
```

Обработчики зарегистрированы в `main.py`:

- `BookNotFound` → `404` с текстом `Book with id=X not found`
- `RequestValidationError` (Pydantic, invalid JSON, невалидный `Path`/`Query`) → `400` с обобщённым текстом (`Cannot create book with invalid payload` для `POST /api/books`, `Invalid request parameters` для остального)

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

Два уровня:

| Папка                      | Тип         | Что тестирует                                                      |
| -------------------------- | ----------- | ------------------------------------------------------------------ |
| `tests/test_unit/`         | unit        | Pydantic-схемы: валидаторы, диапазоны, trim, extra-ignore. Без БД. |
| `tests/test_integrations/` | integration | Репозиторий, сервис, API. С реальной PostgreSQL (`library_test`).  |

### Подготовка

Тестовая БД `library_test`:

- **В Docker** — создаётся автоматически при первом старте `db` (entrypoint в compose).
- **Локально** — создай вручную:
  ```bash
  docker exec -it library-db createdb -U postgres library_test
  ```

Файл `.test.env` в `library-app-backend/` — переменные для тестов (подхватывается через `pytest.ini` → `env_files`):

```dotenv
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=library_test
```

`conftest.py` содержит страховку: если в `settings.db_name` нет `test`, тесты не запустятся.

### Запуск

```bash
cd library-app-backend

pytest -v                                        # всё, подробно
pytest tests/test_unit -v                        # только unit
pytest tests/test_integrations -v                # только integration
pytest tests/test_integrations/test_api.py -v    # только API
pytest -k "search or filter"                     # по именам
pytest -x                                        # стоп на первом падении
```

### Покрытие

| Файл                                   | Что тестирует                                              |
| -------------------------------------- | ---------------------------------------------------------- |
| `test_unit/test_schemas.py`            | Validators, диапазоны, trim, extra-ignore                  |
| `test_integrations/test_repository.py` | Фильтры, LIKE-экранирование, get_by_id, add, delete        |
| `test_integrations/test_service.py`    | BookNotFound, updated_at, нормализация search              |
| `test_integrations/test_api.py`        | Коды ответов, формат ошибок, Path validation, invalid JSON |

**Изоляция:** `db_session` открывает транзакцию, тест в ней работает, в конце — `rollback`. Каждый тест видит пустую БД, даже если сервис вызвал `commit` (коммит идёт на сессию, не на транзакцию теста).

---

## 🧹 Линтер и форматирование

```bash
pip install ruff
ruff check .              # проверить
ruff check . --fix        # автофиксы
ruff format .             # форматирование
```

Конфиг в `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I"]
```

**Перед коммитом:** `ruff check . && ruff format . && pytest -v`.

`ruff` **не входит** в `requirements.txt` — устанавливается отдельно (это dev-инструмент, в прод-образе не нужен).

---

## 🐳 Docker

### Сервисы в `docker-compose.yml`

| Сервис     | Образ / сборка           | Порт (host:container) | Роль                  |
| ---------- | ------------------------ | --------------------- | --------------------- |
| `db`       | `postgres:16-alpine`     | `5432:5432`           | База данных           |
| `backend`  | `./library-app-backend`  | `3000:3000`           | FastAPI под uvicorn   |
| `frontend` | `./library-app-frontend` | `80:80`               | nginx + React `dist/` |

### Backend Dockerfile

Однослойный, `python:3.11-slim`:

- `pip install -r requirements.txt`
- `CMD: alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port 3000`

Миграции накатываются на каждом старте — Alembic идемпотентен (`upgrade head` на уже накатанной схеме ничего не делает).

### Frontend Dockerfile (multi-stage)

```
build:  node:20-alpine → npm ci && npm run build (с ARG VITE_API_URL) → /app/dist
serve:  nginx:alpine   → копирует dist, стандартный nginx.conf на :80
```

**Важно:** `VITE_API_URL` задаётся **на этапе сборки** через `build.args` в compose и вшивается в собранный JS. Значение сейчас — `http://localhost:3000/api`. Если разворачиваешь на другом хосте — измени `VITE_API_URL` в `docker-compose.yml` и пересобери фронт:

```bash
docker compose build frontend
```

**Про CORS:** фронт с `:80` обращается к API на `:3000` напрямую (не через nginx-прокси). Поэтому в `main.py` включён `CORSMiddleware` со списком разрешённых origin'ов: `http://localhost`, `http://localhost:80`, `http://localhost:5173`, `http://127.0.0.1`. При смене домена — добавь его в `allow_origins`.

### Первый запуск с нуля

```bash
docker compose down -v            # снести volume, если что-то осталось
docker compose up --build
```

`depends_on: condition: service_healthy` гарантирует, что бекенд стартует после того, как Postgres готов принимать соединения.

### Полезные команды

```bash
docker compose ps                          # все сервисы running, db — healthy
docker compose logs -f backend             # логи uvicorn
docker compose logs -f db                  # логи postgres
curl http://localhost:3000/api/books       # API напрямую
curl http://localhost                      # фронт (статика)
```

### Создание тестовой БД

Compose-конфиг делает это автоматически через `entrypoint` у `db`:

```yaml
entrypoint: >
  sh -c "
  mkdir -p /docker-entrypoint-initdb.d &&
  echo 'CREATE DATABASE library_test;' > /docker-entrypoint-initdb.d/init-test-db.sql &&
  exec docker-entrypoint.sh postgres
  "
```

При первом старте контейнера postgres выполняет `init-test-db.sql` и создаёт `library_test` рядом с `library`. При повторных стартах (когда `pgdata` уже есть) не срабатывает — БД уже создана.

---

## ⚙️ Переменные окружения

### Backend (`library-app-backend/.env`)

Проект использует **раздельные переменные** для подключения к БД (не единый `DATABASE_URL`):

| Переменная    | Обязательна | Пример (local) | Пример (Docker)                   |
| ------------- | ----------- | -------------- | --------------------------------- |
| `DB_USER`     | ✅          | `postgres`     | `postgres`                        |
| `DB_PASSWORD` | ✅          | `postgres`     | `postgres`                        |
| `DB_HOST`     | ✅          | `localhost`    | `db` (переопределяется в compose) |
| `DB_PORT`     | ✅          | `5432`         | `5432`                            |
| `DB_NAME`     | ✅          | `library`      | `library`                         |

`Settings` в `core/config.py` собирает из них DSN для SQLAlchemy (`postgresql+psycopg://...`).

**Docker:** `backend` получает `.env` через `env_file`, а `DB_HOST: db` **переопределяется** в `environment:` compose — чтобы внутри сети контейнеров бекенд шёл на `db`, а не на `localhost`.

**Local:** используй `DB_HOST=localhost` (или переопределяй в shell перед запуском: `$env:DB_HOST="localhost"; uvicorn ...`).

### Frontend (build-time)

| Переменная     | Где задаётся                               | Пример                      |
| -------------- | ------------------------------------------ | --------------------------- |
| `VITE_API_URL` | `docker-compose.yml → frontend.build.args` | `http://localhost:3000/api` |

Для локальной разработки (`npm run dev`) `VITE_API_URL` не нужен — Vite проксирует `/api` на `http://localhost:3000` через `vite.config.js`.

### Compose (корневой `.env`, опционально)

| Переменная    | По умолчанию |
| ------------- | ------------ |
| `DB_USER`     | `postgres`   |
| `DB_PASSWORD` | `postgres`   |
| `DB_NAME`     | `library`    |
| `DB_PORT`     | `5432`       |

---

## 🗺️ Roadmap

- [x] CRUD по книгам
- [x] Поиск и фильтр
- [x] Pydantic-валидация + CHECK-констрейнты
- [x] Трёхслойная архитектура
- [x] Alembic + Docker Compose для Postgres
- [x] Тесты (unit + integration, разделены по папкам)
- [x] Линтер `ruff` + форматтер
- [x] Docker full-stack (backend + frontend + db)
- [ ] Catch-all handler для 500 (сейчас FastAPI отдаёт `{"detail": ...}`, не `{"error": ...}`)
- [ ] CI (GitHub Actions)
- [ ] Пагинация (`?limit=&offset=`)
- [ ] Сортировка (`?sort=&order=`)
- [ ] PATCH (частичное обновление)
- [ ] Деплой (Fly.io / VPS)

---

## 🤝 Contributing

Проект учебный, но PR'ы приветствуются. Перед пушем:

```bash
cd library-app-backend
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

## 📄 Лицензия

MIT — делай что хочешь, ссылка на исходник приветствуется.

---
