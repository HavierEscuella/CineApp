# Специфікація CineApp (варіант 17 — онлайн-кінотеатр)

## Актори
Гість, Користувач, Адміністратор.

## Функціональні вимоги
1. **Каталог**: фільми й серіали (сезони → серії), жанри, рейтинг, постер, опис, країна, рік.
2. **Пошук і фільтри**: текст, жанр, рік (діапазон), країна, тип, сортування, пагінація.
3. **Перегляд**: старт відтворення, збереження прогресу, продовження з місця зупинки, вибір якості (480p–2160p).
4. **Акаунти**: реєстрація, вхід (JWT), профіль із улюбленими жанрами.
5. **Підписки**: Free (реклама, до 720p, без Premium-контенту) і Premium (без реклами, до 2160p); оформлення, скасування, автопродовження/завершення планувальником, історія платежів.
6. **Рекомендації**: за переглянутими жанрами, обраними жанрами, популярністю.
7. **Обране та оцінки** 1–10.
8. **Сповіщення**: нові релізи, завершення підписки (in-app, email, push).
9. **Адмін-частина**: CRUD жанрів, фільмів, серіалів, сезонів, серій; користувачі; підписки.
10. **Звіти**: популярні фільми, популярні жанри, активність користувачів, дохід від підписок (таблиця + графік).

## Нефункціональні вимоги
Шарова архітектура (api → services → domain → repositories → models); покриття тестами ≥ 80 %; файли ≤ 200 рядків; mypy strict; REST API з Swagger; PostgreSQL + міграції Alembic; Docker Compose.

## REST API (скорочено)
| Група | Ендпоінти |
|---|---|
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `GET/PATCH /api/me` |
| Каталог | `GET /api/genres`, `/api/catalog/filters`, `/api/media`, `/api/media/{id}` |
| Адмін-каталог | `/api/admin/genres`, `/api/admin/media`, сезони й серії |
| Перегляд | `POST /api/playback/start`, `PUT /api/playback/{view_id}/progress`, `GET /api/me/history` |
| Обране/оцінки | `/api/me/favorites`, `/api/media/{id}/rating`, `GET /api/recommendations` |
| Підписки | `GET /api/plans`, `/api/me/subscription` (POST/GET/DELETE), `/api/me/payments`, `/api/admin/subscriptions` |
| Сповіщення | `/api/notifications` |
| Звіти | `/api/reports/popular-titles`, `popular-genres`, `user-activity`, `subscription-income` |

## Модель даних (15 таблиць)
users, user_profiles, profile_genres, genres, media, media_genres, seasons, episodes, subscriptions, payments, watch_history, view_logs, favorites, ratings, notifications.

## Патерни
Див. таблицю GoF у [README.md](README.md#gof-патерни).
