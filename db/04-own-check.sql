-- Самостоятельная проверка: недопустимый приоритет 'urgent'
BEGIN;
INSERT INTO tasks (title, priority, owner_id)
SELECT 'Проверка неверного приоритета', 'urgent', id FROM users
WHERE email = 'student01@example.invalid';
ROLLBACK;
