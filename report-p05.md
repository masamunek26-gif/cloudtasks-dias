# Отчёт по практической работе №5: REST API задач CloudTasks

- **Студент:** Диас Жумагулов (`masamunek26-gif`)
- **Репозиторий:** https://github.com/masamunek26-gif/cloudtasks-dias
- **Проект:** CloudTasks, версия `0.2.0`
- **Команда запуска:** `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`

## 1. Цель работы

Реализовать REST API для управления задачами (`/tasks`) в приложении CloudTasks с использованием моделей Pydantic, хранилища в памяти, полного цикла CRUD (`POST`, `GET`, `PUT`, `DELETE`), фильтрации по статусу и валидации данных. Проверить коды ответов `201`, `200`, `204`, `404`, `422`, документацию OpenAPI (`/docs`) и потерю данных после перезапуска процесса.

## 2. Выполненные изменения

- Создана схема данных `app/schemas/task.py` (и пустой `app/schemas/__init__.py`):
  - `TaskInput`: поля `title` (1–120 символов, очистка пробелов), `description` (по умолчанию `""`), `status` (`new` | `in_progress` | `done`), `priority` (`low` | `normal` | `high`). Включено `extra="forbid"`.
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
| 13 | `GET /tasks` (до перезапуска Uvicorn) | `200` | `[{"title":"string","description":"","status":"new","priority":"normal","id":2}]` | Созданная задача хранится в памяти процесса. |
| 14 | `GET /tasks` (после перезапуска Uvicorn) | `200` | `[]` | Данные в памяти процесса очистились после перезапуска. |
| 15 | `GET /health` (после перезапуска Uvicorn) | `200` | `{"status":"ok"}` | Приложение работает корректно в новом процессе. |

## 4. Собственный сценарий с двумя задачами

1. Создана первая задача с `priority: "high"` (получила `id: 1`).
2. Создана вторая задача с `priority: "normal"` (получила `id: 2`).
3. Полным `PUT /tasks/1` первая задача переведена в `status: "done"` с сохранением описания и приоритета `high`.
4. Запрос `GET /tasks?status=done` вернул только первую задачу (`id: 1`).
5. Вторая задача удалена (`DELETE /tasks/2` → `204 No Content`).
6. Первая задача оставлена для эксперимента с перезапуском сервера.

## 5. Анализ моделей, OpenAPI и границ хранения

1. **Различие `TaskInput` и `TaskOut`:** входная модель `TaskInput` описывает только поля, которые передаёт клиент (`title`, `description`, `status`, `priority`), и запрещает лишние поля (`extra="forbid"`), поэтому клиент не может передать свой `id`. Выходная модель `TaskOut` наследует `TaskInput` и добавляет серверный `id: int` (`gt=0`).
2. **Полная замена при `PUT`:** метод `PUT /tasks/{task_id}` полностью заменяет состояние задачи. Если не передать необязательное поле (например, `description` или `priority`), оно сбросится к значению по умолчанию.
3. **Назначение OpenAPI (`/docs`):** FastAPI автоматически формирует спецификацию OpenAPI на основе маршрутов и Pydantic-моделей. Интерфейс Swagger UI (`/docs`) позволяет увидеть все методы, параметры, схемы `TaskInput`/`TaskOut`, коды ответов (`201`, `200`, `204`, `404`, `422`) и отправлять реальные запросы.
4. **Потеря данных при перезапуске:** хранилище `tasks` находится в оперативной памяти одного процесса Uvicorn. При остановке и повторном запуске сервера словарь очищается, а счётчик `count(1)` начинается заново. Код и документация сохраняются в GitHub, но состояние памяти — нет.
5. **Восстановление и преемственность:** после перезапуска `GET /health` возвращает `200 OK` (`{"status":"ok"}`). Прежние базовые маршруты (`/`, `/health`, `/about`, `/info`) и учебная группа `/lab` сохранены и работают без изменений.

## 6. Подтверждения

- **`docs-create-task.png`** — выполненный `POST /tasks` в `/docs` с собственным значением `title`, кодом `201` и серверным `id`.
- **`restart-tasks.png`** — сравнение `GET /tasks` до перезапуска (непустой список) и после перезапуска (`200` и `[]`).



 



 