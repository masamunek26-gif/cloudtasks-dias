DO $$
BEGIN
    -- 1. Повтор email
    BEGIN
        INSERT INTO users (name, email) VALUES ('Дубль', 'student01@example.invalid');
        RAISE EXCEPTION 'FAIL: повтор email не был отклонён';
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'PASS 1/5: повтор email отклонён (unique_violation)';
    END;

    -- 2. Несуществующий owner_id
    BEGIN
        INSERT INTO tasks (title, owner_id) VALUES ('Без владельца', 999999);
        RAISE EXCEPTION 'FAIL: несуществующий owner_id не был отклонён';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'PASS 2/5: несуществующий owner_id отклонён (foreign_key_violation)';
    END;

    -- 3. Неверный status
    BEGIN
        INSERT INTO tasks (title, status, owner_id)
        SELECT 'Плохой статус', 'closed', id FROM users WHERE email = 'student01@example.invalid';
        RAISE EXCEPTION 'FAIL: неверный status не был отклонён';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PASS 3/5: неверный status отклонён (check_violation)';
    END;

    -- 4. Пустое название title
    BEGIN
        INSERT INTO tasks (title, owner_id)
        SELECT '   ', id FROM users WHERE email = 'student01@example.invalid';
        RAISE EXCEPTION 'FAIL: пустое title не было отклонено';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PASS 4/5: пустое title отклонено (check_violation)';
    END;

    -- 5. Удаление пользователя с задачами (RESTRICT)
    BEGIN
        DELETE FROM users WHERE email = 'student01@example.invalid';
        RAISE EXCEPTION 'FAIL: удаление владельца с задачами не было отклонено';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'PASS 5/5: удаление владельца с задачами отклонено (ON DELETE RESTRICT)';
    END;
END $$;
