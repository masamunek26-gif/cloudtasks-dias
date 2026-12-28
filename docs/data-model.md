cat <<'EOF' > docs/data-model.md
# Модель данных CloudTasks (Модуль 3, Занятие 14)

## Сущности

### 1. User (`users`) — профиль владельца задач
* `id` (`INTEGER`, `GENERATED ALWAYS AS IDENTITY`, `PRIMARY KEY`) — уникальный серверный идентификатор.
* `name` (`TEXT`, `NOT NULL`, `CHECK`) — имя пользователя (от 1 до 120 символов без лишних пробелов).
* `email` (`TEXT`, `NOT NULL`, `UNIQUE`, `CHECK`) — нормализованный адрес электронной почты (в нижнем регистре, содержит `@`).
* `role` (`TEXT`, `NOT NULL`, `DEFAULT 'user'`, `CHECK`) — роль (`user` или `admin`).
* `created_at` (`TIMESTAMPTZ`, `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`) — дата и время создания профиля.

### 2. Task (`tasks`) — личная задача
* `id` (`INTEGER`, `GENERATED ALWAYS AS IDENTITY`, `PRIMARY KEY`) — уникальный идентификатор задачи.
* `title` (`TEXT`, `NOT NULL`, `CHECK`) — название задачи (1–120 символов, без пробелов по краям).
* `description` (`TEXT`, `NOT NULL`, `DEFAULT ''`, `CHECK`) — описание (до 2000 символов).
* `status` (`TEXT`, `NOT NULL`, `DEFAULT 'new'`, `CHECK`) — статус (`new`, `in_progress`, `done`).
* `priority` (`TEXT`, `NOT NULL`, `DEFAULT 'normal'`, `CHECK`) — приоритет (`low`, `normal`, `high`).
* `due_date` (`DATE`, допускает `NULL`) — необязательный срок выполнения.
* `owner_id` (`INTEGER`, `NOT NULL`, `FOREIGN KEY`) — ссылка на `users(id)` (`ON DELETE RESTRICT`).
* `created_at` (`TIMESTAMPTZ`, `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`) — момент создания.
* `updated_at` (`TIMESTAMPTZ`, `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP`) — момент создания/обновления (автоматическое обновление при `UPDATE` будет реализовано на уровне приложения).

## Связи и ограничения целостности
* **Связь «один ко многим»:** один пользователь (`users`) может иметь ноль, одну или много задач (`tasks`). Каждая задача принадлежит ровно одному владельцу (`tasks.owner_id -> users.id`).
* **Запрет удаления владельца с задачами:** `ON DELETE RESTRICT` не позволяет удалить профиль пользователя, пока за ним числятся задачи.
* **Почему `email` уникален, а `title` — нет:** `email` однозначно идентифицирует профиль пользователя в системе, поэтому дубликаты недопустимы. Названия задач (`title`) могут естественно повторяться (например, «Подготовить отчёт» у разных пользователей или в разные дни), поэтому уникальным ключом служит `id`.
* **Пароль (`password_hash`):** на текущем этапе аутентификация не реализована, профили не являются учётными записями для входа. Поле `password_hash` будет добавлено миграцией на занятиях 17–18.
EOF
