# CloudTasks начальный проект

Это готовый проверочный сервер занятия №2. Создание собственного сервера предусмотрено занятием №4. Запускать команды из корня проекта.

```bash
python -m pip install -r requirements-lock.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

В другом терминале: `curl http://127.0.0.1:8000/health`. Ожидается `{"status":"ok"}`. В Codespaces открыть порт 8000 через панель Ports; проверить `/`, `/health`, `/docs`. URL Codespaces не является постоянным production-развёртыванием.

Преподаватель: опубликовать этот каталог как шаблонный репозиторий, выполнить облачную приёмку из спецификации. Файл compose.lab.yml предназначен только для пробы PostgreSQL; переменная LAB_DB_PASSWORD должна быть задана до запуска. Не хранить пароль в репозитории.

## Структура проекта

- `app/main.py` — точка входа, создание объекта `FastAPI` и подключение маршрутов.
- `app/api/routes.py` — описание маршрутов (`/`, `/health`, `/about`, `/info`).
- `docs/architecture.md` — архитектурная записка и план развития.
- `docs/architecture.png` — архитектурная схема проекта.
- Запуск: `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`

## REST API задач (`/tasks`)

Реализован в `app/api/tasks.py` с моделями `TaskInput` и `TaskOut` (`app/schemas/task.py`). Контракт описан в `docs/api-tasks.md`.

### Запуск

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

## Статус второго модуля

Второй модуль завершён: работают HTTP-лаборатория (`/lab`) и REST API задач (`/tasks`). Контракт описан в `docs/api-tasks.md` и `docs/api-review.md`, план — в `docs/module02-plan.md`. На текущем этапе данные задач хранятся в памяти процесса. Следующий этап — подключение PostgreSQL и постоянное хранение.

## Текущее состояние (Модуль 3, Занятие 14)
Структура PostgreSQL создана (`users`, `tasks`, ограничения и проверки в `db/`, модель в `docs/data-model.md`). API пока использует память; подключение БД предстоит на занятии 16.
