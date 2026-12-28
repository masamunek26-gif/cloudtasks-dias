# Отчёт по практике №14.1: База данных CloudTasks

## 1. Исходное состояние и лабораторная среда
* **Репозиторий:** `https://github.com/masamunek26-gif/cloudtasks-dias`
* **Ветвь:** `feature/module03-schema`
* **Исходное состояние:** REST API (версия `0.2.0`) реализован на FastAPI и хранит задачи в словаре Python в оперативной памяти процесса. Все прежние файлы, маршруты и HTTP-лаборатория сохранены.
* **Среда БД:** PostgreSQL 16 (`postgres:16-bookworm`), запущенный через готовую службу `db` из `compose.lab.yml` (данные сохраняются в именованном томе `cloudtasks-dias_lab_db` / `lab_db`).
* **Различие пользователей:** служебный пользователь PostgreSQL (`cloudtasks`) используется самой СУБД для подключения к базе данных и выполнения SQL-запросов. Записи в таблице `users` — это учебные профили предметной области (владельцы задач), не являющиеся учётными записями СУБД или готовыми аккаунтами для входа.

## 2. Модель данных
Проектирование зафиксировано в `docs/data-model.md`. Выделены две сущности:
* **`users` (Пользователь):** `id` (PK, `GENERATED ALWAYS AS IDENTITY`), `name` (`TEXT`, `NOT NULL`, `CHECK` 1–120), `email` (`TEXT`, `NOT NULL`, `UNIQUE`, `CHECK` нижний регистр и `@`), `role` (`TEXT`, `NOT NULL`, `DEFAULT 'user'`, `CHECK` в `user`/`admin`), `created_at` (`TIMESTAMPTZ`, `DEFAULT CURRENT_TIMESTAMP`).
* **`tasks` (Задача):** `id` (PK, `GENERATED ALWAYS AS IDENTITY`), `title` (`TEXT`, `NOT NULL`, `CHECK` 1–120 без пробелов по краям), `description` (`TEXT`, `NOT NULL`, `DEFAULT ''`, `CHECK` <= 2000), `status` (`TEXT`, `NOT NULL`, `DEFAULT 'new'`, `CHECK` в `new`/`in_progress`/`done`), `priority` (`TEXT`, `NOT NULL`, `DEFAULT 'normal'`, `CHECK` в `low`/`normal`/`high`), `due_date` (`DATE`, допускает `NULL`), `owner_id` (`INTEGER`, `NOT NULL`, FK -> `users(id)`), `created_at` / `updated_at` (`TIMESTAMPTZ`, `DEFAULT CURRENT_TIMESTAMP`).

**Связь и правила:** реализована связь «один ко многим» (`users.id` -> `tasks.owner_id`). Для внешнего ключа `tasks_owner_fk` задано правило `ON DELETE RESTRICT` — удаление владельца, у которого есть задачи, запрещено. Поле `email` сделано уникальным для идентификации профиля, а `title` не уникально, так как названия задач могут повторяться.

## 3. Создание схемы и учебных данных
Схема применена скриптом `db/01-schema.sql` в транзакции (`BEGIN`/`COMMIT`). Обе таблицы, первичные ключи, ограничения `UNIQUE`, `NOT NULL`, `CHECK`, `DEFAULT` и внешний ключ `tasks_owner_fk` успешно созданы (подтверждение на снимке `db-schema.png`).

Учебные данные добавлены скриптом `db/02-demo.sql`:
* 1 профиль: `Учебный пользователь` (`student01@example.invalid`).
* 2 задачи: `Спроектировать базу CloudTasks` (`new`/`normal`) и `Проверить связь таблиц` (`in_progress`/`high`), `due_date` = `NULL`.

Фактический результат `JOIN`:
- id=1 | Спроектировать базу CloudTasks | new | normal | NULL | student01@example.invalid
- id=2 | Проверить связь таблиц | in_progress | high | NULL | student01@example.invalid

## 4. Проверки ограничений целостности (`db/03-checks.sql`)
Проверены пять обязательных отказов (все изменения откатывались, исходные строки не изменены):
1. Повторный `email` — отказ `UNIQUE` (`unique_violation`).
2. Несуществующий `owner_id` — отказ `FOREIGN KEY` (`foreign_key_violation`).
3. Неверный `status` — отказ `CHECK` (`check_violation`).
4. Пустое `title` — отказ `CHECK` (`check_violation`).
5. Удаление пользователя с задачами — отказ `ON DELETE RESTRICT` (`foreign_key_violation`).

## 5. Самостоятельная часть (`db/04-own-check.sql`)
* **Проверка `priority = 'urgent'`:** PostgreSQL отклонил вставку с нарушением ограничения `CHECK` **`tasks_priority_check`**, после чего транзакция отменена через `ROLLBACK`.
* **Запрос задач со статусом `in_progress`:**
  `SELECT t.id, t.title, t.status, t.priority, u.email AS owner FROM tasks AS t JOIN users AS u ON u.id = t.owner_id WHERE t.status = 'in_progress' ORDER BY t.id;`
  Результат: `id=2 | Проверить связь таблиц | in_progress | high | student01@example.invalid` (1 row).

## 6. Проверка сохранности и границы текущей реализации
* **Перезапуск службы БД (`docker compose -f compose.lab.yml restart db`):** после перезапуска `id`, названия, статусы и владелец обеих задач полностью совпали с состоянием до перезапуска, так как данные хранятся в именованном томе `lab_db`.
* **Независимость API и БД:** при перезапуске процесса FastAPI задачи из словаря Python в оперативной памяти исчезают, тогда как записи в PostgreSQL сохраняются.
* **Границы текущего этапа:**
  1. FastAPI пока **не подключён** к PostgreSQL (подключение будет выполнено на занятии 16).
  2. Поле `password_hash`, вход в систему и проверка прав ещё **не реализованы** (занятия 17–18).
  3. Внешний ключ `FOREIGN KEY` лишь гарантирует, что `owner_id` ссылается на существующего пользователя, но **не заменяет авторизацию**.
  4. `DEFAULT CURRENT_TIMESTAMP` для `updated_at` срабатывает только при `INSERT`; при последующем `UPDATE` время автоматически не обновляется.

## 7. Ссылки и подтверждения
* **Репозиторий:** `https://github.com/masamunek26-gif/cloudtasks-dias`
* **Ветвь:** `feature/module03-schema`
* **Приложенные снимки:** `db-schema.png`, `db-checks.png`
