BEGIN;
INSERT INTO users (name, email) VALUES ('Учебный пользователь', 'student01@example.invalid');
INSERT INTO tasks (title, description, owner_id)
SELECT 'Спроектировать базу CloudTasks', 'Занятие 14', id FROM users
WHERE email = 'student01@example.invalid';
INSERT INTO tasks (title, status, priority, owner_id)
SELECT 'Проверить связь таблиц', 'in_progress', 'high', id FROM users
WHERE email = 'student01@example.invalid';
COMMIT;
