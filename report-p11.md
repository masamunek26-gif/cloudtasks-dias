# Отчёт по практике 22: Контейнеризация CloudTasks

## 1. Исходное состояние и среда
- Исходный этап: `0.4.0` / `002_auth` (ветка `feature/module04-config`).
- Результат: `0.4.1` / `002_auth` (ветка `feature/module04-containers`).
- Docker Engine: `29.10.2-3`, Docker Compose: `v2.40.3`.
- Прежний проект Compose: `cloudtasks-dias`.
- Прежний том PostgreSQL: `cloudtasks-dias_lab_db`.

## 2. Образ `cloudtasks:0.4.1` и секреты
- Создан `Dockerfile` на базе `python:3.12-slim-bookworm`. Все 4 requirements-файла копируются и устанавливаются с `pip check` до копирования кода для эффективного использования кэша.
- Запуск от непривилегированного пользователя: `User=10001:10001`.
- `CMD` запускает `uvicorn` на `0.0.0.0:8000` без `--reload`; `EXPOSE 8000` документирует порт, а `ports: 127.0.0.1:8000:8000` в `compose.app.yml` публикует его локально на хосте.
- Создан `.dockerignore` (исключены `.env`, `.env.*`, `.git`, `.venv*`, кэш, скриншоты, отчёты).
- Проверка отсутствия `.env` в образе: `env_absent= True`. Секреты передаются только при запуске контейнера и не раскрыты в отчёте.

## 3. Сеть Compose, миграции и контракт
- Порядок запуска файлов: `-f compose.lab.yml -f compose.app.yml`.
- Внутри `api` используется `DB_HOST=db` и порт `5432` (имя сервиса в сети Compose), так как `127.0.0.1`/`localhost` внутри `api` указывает на loopback самого контейнера API, где нет PostgreSQL.
- `config_check`: `db_host: "db"`, `db_port: 5432`, `db_password_set: true`, `auth_secret_set: true`.
- `db_check`: подключение `('cloudtasks', 'cloudtasks')`, прежние задачи сохранены (включая id `13`, `Задача пользователя А`, `owner_id=4`).
- `alembic current`: `002_auth (head)`; `alembic check`: `No new upgrade operations detected.`
- `GET /`: `{"service":"CloudTasks","version":"0.4.1"}`; `GET /health`: `{"status":"ok"}`.
- `GET /tasks` без авторизации: `401`.

## 4. Сохранность данных при пересоздании API
- Выполнено `up -d --no-deps --force-recreate api`: пересоздан только контейнер `api`, контейнер `db` и том `cloudtasks-dias_lab_db` не затрагивались.
- Повторный `db_check` подтвердил сохранность всех задач (`id 2, 11, 12, 13`).

## 5. Самостоятельный опыт с образом
- В `app/api/routes.py` в `/about` изменено поле `stage` на `"Контейнерная лаборатория (0.4.1)"`.
- После `restart api` контейнер продолжил возвращать старое значение `"Первое серверное приложение"`, так как `restart` не обновляет образ.
- После `build api` (пересобрался слой `COPY app`) и `up -d --no-deps --force-recreate api` эндпоинт `/about` вернул новое значение `"Контейнерная лаборатория (0.4.1)"`, а данные в БД остались неизменными.

## 6. Границы работы
Контейнеризация выполнена в локальной лаборатории с использованием прежнего тома PostgreSQL. Публикация образа в registry и production-развёртывание не выполнялись.
