# Отчёт по практике №16.1: Постоянное хранение задач CloudTasks

## 1. Исходное состояние и параметры среды
* **Репозиторий:** `https://github.com/masamunek26-gif/cloudtasks-dias`
* **Ветвь:** `feature/module03-db-api`
* **Версия API:** `0.3.0` (сохранены все маршруты `/health`, `/about`, `/info`, `/lab` и `/tasks`).
* **Параметры среды (без пароля):** `DB_HOST=127.0.0.1`, `DB_PORT=5432`, `DB_USER=cloudtasks`, `DB_NAME=cloudtasks`; пароль передаётся через скрытую переменную `LAB_DB_PASSWORD`.
* **Исходные данные занятия 14:** профиль `student01@example.invalid` (`id=1`) и задача `id=2` («Проверить связь таблиц»).

## 2. Модели данных, ORM и работа с Session
* **Соответствие ORM реальным таблицам:** SQLAlchemy-модели `User` (`users`) и `Task` (`tasks`) полностью отражают структуру занятия 14 (`Identity(always=True)`, `TEXT`, `DATE`, `TIMESTAMPTZ`, `NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY owner_id` с `ON DELETE RESTRICT`).
* **Разделение представлений:**
  * `TaskInput` (Pydantic) — только разрешённые входные поля (`title`, `description`, `status`, `priority`, `due_date`), без `id`, `owner_id` и временных меток.
  * `Task` (SQLAlchemy) — объект хранения в PostgreSQL.
  * `TaskOut` (Pydantic, `from_attributes=True`) — ответ клиенту с серверными полями `id`, `owner_id`, `created_at`, `updated_at`.
* **Session и транзакции:** `Engine` создаётся один раз на процесс, а `Session` выдаётся на каждый запрос через зависимость `get_db` с закрытием и `rollback` при исключении. Изменения фиксируются через `commit()`, а серверные значения подтягиваются через `refresh()`.

## 3. Принятие существующей схемы под управление Alembic
* **Результат `verify_stage14`:** `PASS: users/tasks соответствуют схеме занятия 14; данные не изменены`.
* **Номер baseline:** `001_stage14 (head)`.
* **Почему использован `stamp`:** таблицы `users` и `tasks` уже были созданы вручную на занятии 14. Выполнение `upgrade` с `CREATE TABLE` вызвало бы ошибку `relation already exists`. Команда `alembic stamp 001_stage14` не выполняет DDL и не удаляет данные — она только записывает текущую версию схемы в таблицу `alembic_version`.
* **Вывод `alembic current` и `alembic check`:** `001_stage14 (head)` / `No new upgrade operations detected.`
* **Сохранность старых строк (`scripts.db_check`):** `Connection: ('cloudtasks', 'cloudtasks')`, прежние задачи с `id=1` и `id=2` подтверждены.

## 4. Постоянный CRUD и самостоятельная реализация PUT / DELETE
* **Самостоятельные функции сервиса (`app/services/tasks.py`):**
  * `replace_task(db, task_id, payload)` — находит задачу (или `404`), перезаписывает все поля из `payload.model_dump()`, сохраняет `id`, `owner_id` и `created_at`, явно обновляет `updated_at = datetime.now(timezone.utc)`, выполняет `commit_change` и `refresh`.
  * `delete_task(db, task_id)` — находит задачу (или `404`), выполняет `db.delete(task)` и `commit_change`, возвращает `Response(status_code=204)` с пустым телом.
* **Полный характер PUT:** при передаче только `title` и `status='in_progress'` пропущенные необязательные поля сбрасываются к значениям по умолчанию (`description=""`, `priority="normal"`, `due_date=null`), но владелец (`owner_id`), `id` и `created_at` не меняются.
* **Фактические ответы CRUD:**
  * `POST /tasks` (201): создана контрольная задача `id=12`, заголовок нормализован (`"Подключить PostgreSQL"`), `description="Проверка постоянного хранения"`, `status="new"`, `priority="high"`, `due_date="2026-12-01"`, `owner_id=1`.
  * `GET /tasks`, `GET /tasks/{id}`, `PUT /tasks/{id}`: возвращают `200`.
  * `DELETE /tasks/{id}`: возвращает `204` с пустым телом (повторный `GET` возвращает `404`).

## 5. Валидация (422) и самостоятельный опыт
Проверены отдельные запросы (число строк в БД после отказов не изменилось):
* **Самостоятельный опыт (`id: 999` в теле POST):** сервер вернул **`422`** (`Error: response status is 422`), новая строка в БД не создана.
* `title` из пробелов, неверные `status`/`priority`, некорректный `due_date`, лишний `owner_id` также отклоняются на уровне Pydantic с кодом `422`.

## 6. Проверка сохранности (API и SQL)
* **Сопоставление API и SQL по фактическому `id` (`psql` после остановки FastAPI):**
  ```text
   id |         title          |   status    | priority |  due_date  | owner_id |          created_at           |          updated_at           
  ----+------------------------+-------------+----------+------------+----------+-------------------------------+-------------------------------
    2 | Проверить связь таблиц | in_progress | high     |            |        1 | 2026-12-28 11:01:07.614168+00 | 2026-12-28 11:01:07.614168+00
   11 | string                 | new         | normal   | 2026-12-28 |        1 | 2026-12-28 11:22:02.288461+00 | 2026-12-28 11:22:02.288461+00
   12 | Подключить PostgreSQL  | new         | high     | 2026-12-01 |        1 | 2026-12-28 11:25:03.46316+00  | 2026-12-28 11:25:03.46316+00
  (3 rows)
