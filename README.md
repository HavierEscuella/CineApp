# CineApp — онлайн-кінотеатр

Пет-проєкт (варіант 17 методички «Документування та патерни проєктування ПЗ»).

CineApp — каталог фільмів і серіалів із жанрами, рейтингом, постерами та описами; пошук і фільтри за жанром, роком і країною; перегляд у різній якості; реєстрація та профілі; підписки (безкоштовна з рекламою / Premium без реклами); рекомендації за переглядами; обране; звіти для адміністратора (популярні фільми й жанри, активність користувачів, дохід від підписок).

- Специфікація: [SPEC.md](SPEC.md)
- Правила коду: [CODE_STYLE.md](CODE_STYLE.md)
- Діаграми (PlantUML): [docs/diagrams](docs/diagrams)

## Технології

| Частина | Стек |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, PyJWT, bcrypt, APScheduler |
| База даних | PostgreSQL 16 (у тестах — SQLite in-memory) |
| Frontend | React 18, TypeScript, Vite, React Router, TanStack Query, Recharts |
| Якість | pytest + coverage, black, mypy (strict), flake8, ESLint, Prettier, Vitest + Testing Library |
| Інфраструктура | Docker Compose: `db`, `backend`, `frontend` (nginx) |

## Швидкий старт (Docker)

```bash
docker compose up --build
```

| Сервіс | Адреса |
|---|---|
| Веб-застосунок | http://localhost:3000 |
| Swagger | http://localhost:8000/docs |
| PostgreSQL | `localhost:5432`, БД/користувач/пароль `cineapp` |

На старті backend застосовує міграції та `scripts/seed.py`: адміністратор, 10 жанрів, 14 фільмів і 4 серіали.

**Адміністратор:** `admin@cineapp.dev` / `admin12345` (змінні `ADMIN_EMAIL`, `ADMIN_PASSWORD`). Звичайного користувача створіть через «Реєстрація».

| Змінна | Призначення | За замовчуванням |
|---|---|---|
| `DATABASE_URL` | рядок підключення SQLAlchemy | SQLite-файл |
| `JWT_SECRET` | ключ підпису токенів | `dev-secret-change-me` |
| `JWT_EXPIRE_MINUTES` | час життя токена | 1440 |
| `NOTIFICATIONS_DRY_RUN` | лише логувати email/push | `true` |
| `SCHEDULER_ENABLED` | планувальник підписок (кожні 30 хв) | `false` (у compose `true`) |
| `EXPIRY_WARNING_DAYS` | за скільки днів попереджати про кінець підписки | 3 |
| `CORS_ORIGINS` | дозволені origin через кому | `http://localhost:5173` |

## Локальна розробка

```bash
# backend
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Linux/macOS: .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head && python -m scripts.seed
uvicorn app.main:app --reload                           # http://localhost:8000/docs

# frontend
cd frontend
npm install && npm run dev                              # http://localhost:5173
```

Для PostgreSQL: `docker compose up db` і `DATABASE_URL=postgresql+psycopg://cineapp:cineapp@localhost:5432/cineapp`.

### Перевірки

```bash
cd backend && python -m pytest && black --check . && python -m mypy app && flake8
cd frontend && npm test && npm run lint && npm run typecheck && npm run format:check && npm run build
bash tools/check_file_length.sh      # жоден файл не довший за 200 рядків
```

Обмеження: SQLite (тести) не вміє регістронезалежний пошук для кирилиці через `ilike`; у PostgreSQL це працює.

## Структура

```
backend/app/
  api/            роутери FastAPI, залежності, мапінг помилок у HTTP
  services/       сценарії використання, Facade, ServiceContainer (DI)
  domain/         бізнес-логіка і GoF-патерни (без фреймворків)
  repositories/   доступ до даних
  models/         ORM, 15 таблиць
  scheduler.py    APScheduler: продовження і завершення підписок
frontend/src/     api, queries, components, pages (user + admin)
docs/diagrams/    UML (.puml)
```

## GoF-патерни

| Патерн | Де | Навіщо |
|---|---|---|
| Composite (+Iterator) | `domain/catalog/components.py` | Фільм / Серіал → Сезон → Серія; `playables()` обходить дерево |
| Builder + Director | `domain/catalog/query.py` | покрокова побудова запиту каталогу, готові пресети |
| Abstract Factory | `domain/plans/factories.py` | Free/Premium створюють узгоджені `QualityPolicy` і `AdPolicy` |
| Proxy | `domain/streaming/sources.py` (`AccessControlProxy`) | перевірка Premium-доступу й якості перед потоком |
| Decorator | `domain/streaming/sources.py` (`AdInsertionDecorator`) | вставка рекламних пауз для безкоштовного плану |
| Strategy | `domain/recommendations/` | рекомендації за переглянутими / обраними жанрами / популярністю |
| Observer | `domain/events/` | подія перегляду → історія, час перегляду, «завершено»; публікація → сповіщення |
| Adapter | `domain/payments/gateway.py`, `domain/notifications/adapters.py` | картковий процесор і email/push до єдиних інтерфейсів |
| Template Method | `domain/reports/base.py` | звіти з одним алгоритмом `generate()` |
| Facade | `services/playback_facade.py`, `subscription_facade.py` | один вхід для складних сценаріїв |
| Factory Method | `domain/catalog/assembler.py` | складання дерева Composite з ORM-моделей |

GRASP/SOLID: Information Expert, Low Coupling, Pure Fabrication (ServiceContainer, MediaAssembler); залежності через Protocol-порти (DIP), нові плани/стратегії/звіти додаються без зміни наявного коду (OCP).

## Ролі

- **Гість** — реєстрація, вхід, перегляд каталогу.
- **Користувач** — профіль, перегляд, обране, оцінки, рекомендації, підписка, сповіщення.
- **Адміністратор** — `/admin/*`: жанри, фільми/серіали з сезонами та серіями, користувачі, підписки, звіти.
