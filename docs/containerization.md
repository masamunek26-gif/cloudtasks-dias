# Контейнеризация CloudTasks

## 1. Образ API (`Dockerfile`)
- Базовый образ: `python:3.12-slim-bookworm`.
- Зависимости копируются и устанавливаются из `requirements-lock.txt` (включая `requirements-db.txt`, `requirements-auth.txt`, `requirements-config.txt`) **до** копирования кода, чтобы кэшировать слой пакетов.
- Процесс работает от непривилегированного пользователя `cloudtasks` (`UID/GID 10001:10001`).
- `CMD` запускает Uvicorn на `0.0.0.0:8000` без `--reload`.
- `EXPOSE 8000` только документирует порт; публикация на хост (`127.0.0.1:8000:8000`) задаётся в `compose.app.yml`.

## 2. Сеть Compose и секреты
- Проект Compose: `cloudtasks-dias`, том PostgreSQL: `cloudtasks-dias_lab_db`.
- Базовый файл `compose.lab.yml` не изменяется; `compose.app.yml` подключается вторым файлом.
- Внутри контейнера `api` используется `DB_HOST=db` и внутренний порт `5432`, так как `127.0.0.1` внутри `api` указывает на сам контейнер API.
- `.dockerignore` исключает `.env`, `.env.*`, `.git`, `.venv*`, кэш и отчёты; секреты передаются только при запуске контейнера через `environment`.
