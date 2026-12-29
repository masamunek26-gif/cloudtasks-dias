# Отчёт по Практике 18.1 — Вход и ролевой доступ CloudTasks (v0.3.1)

- **Ветка:** `feature/module03-auth`
- **Версия API:** `0.3.1`
- **Миграция Alembic:** `002_auth` (добавлено поле `password_hash` в таблицу `users`, существующие задачи `id=2, 11, 12` сохранены)
- **Хеширование паролей:** Argon2id (`pwdlib` + `argon2-cffi`)
- **Токены:** JWT (`PyJWT`), передача через `Authorization: Bearer <token>`

## 1. Проверка аутентификации и регистрации

| Сценарий | Эндпоинт | Ожидаемый код | Фактический код | Результат |
| :--- | :--- | :---: | :---: | :--- |
| Анонимный доступ к задачам | `GET /tasks` | 401 | **401** | `Invalid or missing credentials` |
| Регистрация Student A | `POST /auth/register` | 201 | **201** | Создан `id=4`, роль `"user"`, пароль и хеш не возвращаются |
| Регистрация Student B | `POST /auth/register` | 201 | **201** | Создан `id=5`, роль `"user"`, пароль и хеш не возвращаются |
| Повторный email | `POST /auth/register` | 409 | **409** | `Email already registered` |
| Попытка передать `"role": "admin"` | `POST /auth/register` | 422 | **422** | `Extra inputs are not permitted` (`extra_forbidden`) |
| Вход с неверным паролем | `POST /auth/login` | 401 | **401** | `Invalid or missing credentials` |
| Вход с верным паролем | `POST /auth/login` | 200 | **200** | Выдан `access_token` (`bearer`) |
| Профиль текущего пользователя | `GET /auth/me` | 200 | **200** | Возвращён профиль `Student A` (`id=4`, `role: "user"`) без хеша |

## 2. Проверка ролевого доступа и изоляции задач

| Сценарий | Пользователь | Эндпоинт | Код | Комментарий |
| :--- | :--- | :--- | :---: | :--- |
| Просмотр списка пользователей (обычный юзер) | Student A (`user`) | `GET /admin/users` | **403** | `Admin access required` |
| Создание своей задачи | Student A (`user`) | `POST /tasks` | **201** | Создана задача `id=13`, `owner_id=4` (`priority: "normal"`) |
| Валидация неверного приоритета (`"medium"`) | Student A (`user`) | `POST /tasks` | **422** | Ожидается `'low'`, `'normal'` или `'high'` |
| Список задач другого пользователя | Student B (`user`) | `GET /tasks` | **200** | Возвращён пустой список `[]`, чужая задача `id=13` скрыта |
| Чтение чужой задачи | Student B (`user`) | `GET /tasks/13` | **403** | `Task access forbidden` |
| Удаление чужой задачи | Student B (`user`) | `DELETE /tasks/13` | **403** | `Task access forbidden` |
| Список пользователей (администратор) | Student A (`admin`) | `GET /admin/users` | **200** | Видны все пользователи (`id=1, 4, 5`) без паролей и хешей |
| Список всех задач (администратор) | Student A (`admin`) | `GET /tasks` | **200** | Видны старые задачи (`id=2, 11, 12`) и новая (`id=13`) |

## 3. Проверка безопасности
- В ответах API и в скриншотах `auth-roles.png`, `task-access.png` отсутствуют пароли, `password_hash`, `LAB_DB_PASSWORD`, `AUTH_SECRET` и значения JWT-токенов.
- Права администратора выданы на уровне БД (`UPDATE users SET role = 'admin' WHERE email = 'student.a@example.invalid'`), самоповышение роли через `/auth/register` заблокировано (`422`).
