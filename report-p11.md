- Репозиторий: https://github.com/masamunek26-gif/cloudtasks-dias
- Ветка: feature/module04-containers
- Финальный коммит: 131e4fb

# Отчёт по практике 22: Контейнеризация CloudTasks

## 1. Исходное состояние и среда
- Исходный этап: `0.4.0` / `002_auth` (ветка `feature/module04-config`).
- Результат: `0.4.1` / `002_auth` (ветка `feature/module04-containers`).
- Docker Engine: `29.10.2-3`, Docker Compose: `v2.40.3`.
- Прежний проект Compose: `cloudtasks-dias`.
- Прежний том PostgreSQL: `cloudtasks-dias_lab_db`.

## 2. Образ `cloudtasks:0.4.1` и секреты
- Создан `Dockerfile` на базе `python:3.12-slim-bookworm`. Все 4 requirements-файла (`requirements-lock.txt`, `requirements-db.txt`, `requirements-auth.txt`, `requirements-config.txt`) копируются и устанавливаются с `pip check` до копирования кода для эффективного использования кэша слоёв.
- Запуск от непривилегированного пользователя: `User=10001:10001` (`cloudtasks`).
- `CMD` запускает `uvicorn` на `0.0.0.0:8000` без `--reload`; `EXPOSE 8000` только документирует порт, а `ports: 127.0.0.1:8000:8000` в `compose.app.yml` публикует его локально на хосте.
- Создан `.dockerignore` (исключены `.env`, `.env.*`, `.git`, `.venv*`, `__pycache__`, `*.pyc`, скриншоты, отчёты).
- Проверка отсутствия `.env` в образе: `env_absent= True`. Секреты (`LAB_DB_PASSWORD`, `AUTH_SECRET`) передаются только при запуске контейнера через `environment` и не раскрываются в отчёте.

## 3. Сеть Compose, миграции и базовый контракт
- Порядок запуска файлов: `-f compose.lab.yml -f compose.app.yml` (базовый `compose.lab.yml` не изменялся).
- Внутри `api` используется `DB_HOST=db` и порт `5432` (имя сервиса в сети Compose), так как `127.0.0.1`/`localhost` внутри `api` указывает на loopback самого контейнера API, где нет PostgreSQL.
- `config_check`: `app_env: "development"`, `db_host: "db"`, `db_port: 5432`, `db_user: "cloudtasks"`, `db_name: "cloudtasks"`, `db_password_set: true`, `auth_secret_set: true`.
- `db_check`: подключение `('cloudtasks', 'cloudtasks')`, прежние задачи сохранены (`id 2, 11, 12, 13`, включая контрольную `13 Задача пользователя А new 4 2026-12-31`).
- `alembic current`: `002_auth (head)`; `alembic check`: `No new upgrade operations detected.`
- `GET /`: `{"service":"CloudTasks","version":"0.4.1"}`; `GET /health`: `{"status":"ok"}`.

## 4. Проверка ролевого доступа и CRUD-контракта
- `GET /tasks` без входа: `401 Unauthorized`.
- Вход и `GET /auth/me` прежнего пользователя: `200 OK`, сохранены прежние `id` и роль.
- Список задач обычного пользователя (`user`): возвращаются только его собственные задачи.
- `GET` / `PUT` / `DELETE` чужой задачи под ролью `user`: `403 Forbidden`, данные не изменены.
- Создание своей временной задачи: `201 Created`, `owner_id` назначен сервером.
- Обновление своей задачи (`PUT`): `200 OK`, поля `id`, `owner_id`, `created_at` сохранены.
- Удаление своей временной задачи (`DELETE`): `204 No Content` без тела, повторный запрос — `404 Not Found`.
- Проверка прежней роли `admin`: разрешённые действия по контракту занятия 18 сохранены.
- Контрольная задача `id 13` и прежние данные не удалялись.

## 5. Сохранность данных при пересоздании API
- Выполнено `up -d --no-deps --force-recreate api`: пересоздан только контейнер `api`, контейнер `db` и том `cloudtasks-dias_lab_db` не затрагивались.
- Повторный `db_check` подтвердил сохранность всех задач (`id 2, 11, 12, 13`). Прежний ключ JWT не менялся, поэтому непросроченные токены продолжают работать.
- Отдельно фиксируется, что сохранение тома не является резервным копированием.

## 6. Самостоятельный опыт с образом
- В `app/api/routes.py` в `/about` изменено поле `stage` на `"Контейнерная лаборатория (0.4.1)"`.
- После `restart api` контейнер продолжил возвращать старое значение `"Первое серверное приложение"`, так как `restart` не обновляет образ и не копирует новый код.
- После `build api` (слои `[2/9]–[5/9]` взяты из кэша, пересобрался слой `[6/9] COPY --chown=10001:10001 app ./app`) и `up -d --no-deps --force-recreate api` эндпоинт `/about` вернул новое значение `"Контейнерная лаборатория (0.4.1)"`, а данные в БД остались неизменными.

## 7. Границы работы
Контейнеризация выполнена в локальной лаборатории с использованием прежнего тома PostgreSQL. Публикация образа в registry и production-развёртывание не выполнялись.
