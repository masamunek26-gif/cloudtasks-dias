import os
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

password = os.environ.get("LAB_DB_PASSWORD")
if not password:
    raise RuntimeError("Задайте LAB_DB_PASSWORD в терминале запуска приложения")

url = URL.create(
    "postgresql+psycopg",
    username=os.environ.get("DB_USER", "cloudtasks"),
    password=password,
    host=os.environ.get("DB_HOST", "127.0.0.1"),
    port=int(os.environ.get("DB_PORT", "5432")),
    database=os.environ.get("DB_NAME", "cloudtasks"),
)
engine = create_engine(url, pool_pre_ping=True, hide_parameters=True,
                       connect_args={"connect_timeout": 5})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db():
    with SessionLocal() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise
