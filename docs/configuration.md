# Конфигурация и перенос среды CloudTasks (v0.4.0)

## Источники настроек и приоритет
1. Переменные среды процесса (пустая строка перекрывает `.env`).
2. Локальный файл `.env` в корне проекта.
3. Значения по умолчанию (только для несекретных параметров).

## Параметры
- `APP_ENV` — метка среды (`development`, `staging`, `production`).
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_NAME` — параметры PostgreSQL.
- `LAB_DB_PASSWORD` — секрет, пароль БД.
- `AUTH_SECRET` — секрет, ключ JWT (не менее 32 байт UTF-8).

## Подготовка и запуск в новой среде
python -m scripts.prepare_local_env
python -m venv .venv-transfer
.venv-transfer/bin/python -m pip install -r requirements-lock.txt
.venv-transfer/bin/python -m pip check
.venv-transfer/bin/python -m scripts.config_check
.venv-transfer/bin/python -m scripts.db_check
.venv-transfer/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
