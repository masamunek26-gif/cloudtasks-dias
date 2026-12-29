# Отчёт по практике 20: Конфигурация и перенос CloudTasks

## 1. Исходное состояние и результат
- Исходный этап: `0.3.1` / `002_auth` (ветка `feature/module03-auth`).
- Результат: `0.4.0` / `002_auth` (ветка `feature/module04-config`).
- БД (`app/db/session.py`) и JWT (`app/core/security.py`) используют единый `Settings` через `get_settings()`. Новые миграции не нужны.

## 2. Приоритеты и безопасные отказы
Приоритет: среда процесса -> `.env` -> значения по умолчанию.

| Опыт | Результат |
| :--- | :--- |
| Обычный запуск `config_check` | `development`, флаги секретов `true` |
| `APP_ENV=staging` | `staging`, `.env` не изменён |
| Повторный обычный запуск | Снова `development` |
| `DB_PORT=70000` | Отказ `RuntimeError: Некорректная конфигурация: DB_PORT` |
| `AUTH_SECRET=''` | Отказ `RuntimeError: Некорректная конфигурация: AUTH_SECRET` |

## 3. Секреты и Git
- `.env` исключён из Git (`.gitignore:7:.env`).
- `.env.example` с пустыми секретами добавлен в репозиторий.

## 4. Отдельная среда `.venv-transfer`
- Интерпретатор: `Python 3.12.11`.
- `pip check`: `No broken requirements found.`
- `db_check`: подключение `('cloudtasks', 'cloudtasks')`, прежние задачи сохранены (id 13, `owner_id=4`).
- `alembic current`: `002_auth (head)`; `alembic check`: без новых операций.
- `GET /`: `{"service": "CloudTasks", "version": "0.4.0"}`; `GET /health`: `{"status": "ok"}`.

## 5. Проверки состояния
- `config_check` — валидация параметров без подключения к БД.
- `db_check` — проверка соединения с PostgreSQL.
- `/health` — доступность процесса FastAPI.

## 6. Самостоятельный опыт и границы
Проверены одноразовое переопределение `APP_ENV=staging` и отказ при `DB_PORT=70000`. Метка `APP_ENV` не меняет схему БД или права. Перенос выполнен в отдельную Python-среду в той же лаборатории с прежним томом БД; контейнеризация API и production-развёртывание не выполнялись.
