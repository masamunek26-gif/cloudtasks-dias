"""Compare existing tables with stage-14 DDL; no permanent changes."""
from pathlib import Path
from uuid import uuid4
from sqlalchemy import inspect, text
from app.db.session import engine


def signature(conn, schema, table):
    inspector = inspect(conn)
    columns = []
    for c in inspector.get_columns(table, schema=schema):
        columns.append((c["name"], str(c["type"]), c["nullable"], c.get("default"), c.get("identity")))
    pk = inspector.get_pk_constraint(table, schema=schema)["constrained_columns"]
    unique = sorted(tuple(u["column_names"]) for u in inspector.get_unique_constraints(table, schema=schema))
    checks = sorted((c["name"], c["sqltext"]) for c in inspector.get_check_constraints(table, schema=schema))
    foreign = sorted((tuple(f["constrained_columns"]), f["referred_table"], tuple(f["referred_columns"]), f["options"].get("ondelete"))
                     for f in inspector.get_foreign_keys(table, schema=schema))
    for f in inspector.get_foreign_keys(table, schema=schema):
        if f.get("referred_schema") not in (None, schema):
            raise RuntimeError("Внешний ключ ведёт в другую схему")
    return columns, pk, unique, checks, foreign


def main():
    ddl = (Path(__file__).resolve().parents[1] / "db/01-schema.sql").read_text()
    ddl = ddl[ddl.index("CREATE TABLE"):ddl.rindex("COMMIT;")]
    scratch = "verify_" + uuid4().hex
    with engine.connect() as conn:
        transaction = conn.begin()
        try:
            existing = set(inspect(conn).get_table_names(schema="public"))
            if not {"users", "tasks"} <= existing:
                raise RuntimeError("Не найдены обе таблицы занятия 14; stamp запрещён")
            actual = {t: signature(conn, "public", t) for t in ("users", "tasks")}
            conn.execute(text(f'CREATE SCHEMA "{scratch}"'))
            conn.execute(text(f'SET LOCAL search_path TO "{scratch}"'))
            conn.exec_driver_sql(ddl)
            expected = {t: signature(conn, scratch, t) for t in ("users", "tasks")}
            for table in actual:
                if actual[table] != expected[table]:
                    raise RuntimeError(f"Структура {table} отличается от занятия 14; stamp запрещён")
            print("PASS: users/tasks соответствуют схеме занятия 14; данные не изменены")
        finally:
            transaction.rollback()


if __name__ == "__main__":
    main()
