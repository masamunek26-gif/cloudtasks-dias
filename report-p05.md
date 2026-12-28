# Отчёт по практической работе №5: REST API задач CloudTasks

- **Студент:** Диас Жумагулов (`masamunek26-gif`)
- **Репозиторий:** https://github.com/masamunek26-gif/cloudtasks-dias
- **Проект:** CloudTasks, версия `0.2.0`

## 1. Цель работы

Реализовать REST API для управления задачами (`/tasks`) в приложении CloudTasks с использованием моделей Pydantic, хранилища в памяти, полного цикла CRUD (`POST`, `GET`, `PUT`, `DELETE`), фильтрации по статусу и валидации данных. Проверить коды ответов `201`, `200`, `204`, `404`, `422` и зафиксировать потерю данных после перезапуска процесса.

## 2. Выполненные изменения

- Создана схема данных `app/schemas/task.py` (и пустой `app/schemas/__init__.py`):
  - `TaskInput`: поля `title` (1–120 символов, очистка пробелов), `description` (по умолчанию `""`), `status` (`new` | `in_progress` | `done`), `priority` (`low` | `normal` | `high`). Включено `extra="forbid"` (запрет лишних полей, включая клиентский `id`).
  - `TaskOut(TaskInput)`: добавляет серверный идентификатор `id: int` (`gt=0`).
- Создан роутер `app/api/tasks.py` (`APIRouter(prefix="/tasks", tags=["Tasks"])`) с хранилищем в памяти `tasks: dict[int, TaskOut] = {}` и счётчиком `itertools.count(1)`.
- В `app/main.py` подключён `tasks_router` при сохранении прежних роутеров `routes` и `http_lab`.
- В `docs/api-tasks.md` добавлена таблица контракта REST API задач.
- В `/docs` отображаются все **14 операций**: 4 базовые (`default`), 5 учебных (`HTTP laboratory`) и 5 операций задач (`Tasks`).

## 3. Таблица проверок REST API

| № | Запрос | HTTP-код | Фактический ответ (основная часть) | Вывод |
|---|---|---|---|---|
| 1 | `GET /tasks` (чистый процесс) | `200` | `[]` | Коллекция пуста, но маршрут существует. |
| 2 | `POST /tasks` (`Study API`) | `201` | `{"title":"Study API","description":"Complete practice 10","status":"new","priority":"normal","id":1}` | Задача создана, сервер назначил `id: 1`. |
| 3 | `GET /tasks/1` | `200` | `{"title":"Study API","description":"Complete practice 10","status":"new","priority":"normal","id":1}` | Созданная задача получена по идентификатору. |
| 4 | `GET /tasks` | `200` | `[{"title":"Study API","description":"Complete practice 10","status":"new","priority":"normal","id":1}]` | Задача присутствует в общем списке. |
| 5 | `PUT /tasks/1` (`status: done`, `priority: high`) | `200` | `{"title":"Study API","description":"Practice completed","status":"done","priority":"high","id":1}` | Полная замена выполнена, `id` сохранён. |
| 6 | `GET /tasks/1` (после `PUT`) | `200` | `{"title":"Study API","description":"Practice completed","status":"done","priority":"high","id":1}` | Изменённое состояние подтверждено чтением. |
| 7 | `GET /tasks?status=done` | `200` | `[{"title":"Study API","description":"Practice completed","status":"done","priority":"high","id":1}]` | Фильтрация по `status=done` работает корректно. |
| 8 | `DELETE /tasks/1` | `204` | *(пустое тело ответа)* | Задача удалена, код `204 No Content`. |
| 9 | `GET /tasks/1` (после `DELETE`) | `404` | `{"detail":"Task not found"}` | Удалённая задача отсутствует в хранилище. |
| 10 | `POST /tasks` (`{"title":"   "}`) | `422` | `{"detail":[{"type":"string_too_short","loc":["body","title"],"msg":"String should have at least 1 character","input":"   ","ctx":{"min_length":1}}]}` | После удаления пробелов `title` пуст — сработала валидация. |
| 11 | `POST /tasks` (`{"title":"Check","status":"finished"}`) | `422` | `{"detail":[{"type":"literal_error","loc":["body","status"],"msg":"Input should be 'new', 'in_progress' or 'done'","input":"finished","ctx":{"expected":"'new', 'in_progress' or 'done'"}}]}` | Недопустимое значение `status`. |
| 12 | `GET /tasks/abc` | `422` | `{"detail":[{"type":"int_parsing","loc":["path","task_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}` | Нечисловой параметр пути `task_id`. |
| 13 | `GET /tasks` (после перезапуска Uvicorn) | `200` | `[]` | Данные в памяти процесса очистились после перезапуска. |
| 14 | `GET /health` (после перезапуска Uvicorn) | `200` | `{"status":"ok"}` | Приложение работает корректно в новом процессе. |

## 4. Выводы по границам хранения и контракту

1. **Разделение `TaskInput` и `TaskOut`:** клиент не передаёт `id` (при передаче лишнего поля возвращается `422` из-за `extra="forbid"`). Сервер назначает `id` при создании и возвращает `TaskOut`.
2. **Полная замена при `PUT`:** при отправке `PUT /tasks/{task_id}` передаются все нужные поля; пропущенные необязательные поля сбрасываются к значениям по умолчанию.
3. **Граница хранения в памяти:** словарь `tasks` существует только в оперативной памяти одного процесса Uvicorn. При перезапуске сервера (или при `--reload`) все задачи исчезают, а счётчик `count(1)` начинается заново. Код и документация сохраняются в GitHub, но состояние памяти — нет. Это обосновывает подключение базы данных (PostgreSQL) в следующих модулях.
4. **Преемственность:** базовые маршруты (`/`, `/health`, `/about`, `/info`) и учебная группа `/lab` сохранены и работают без изменений.

## 5. Подтверждения

- Выполненный `POST /tasks` в `/docs` с ответом `201 Created` и серверным `id`.
- Сравнение списка `GET /tasks` до и после перезапуска Uvicorn (переход от списка с задачей к `[]`).
