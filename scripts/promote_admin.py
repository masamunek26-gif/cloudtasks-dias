from sqlalchemy import select
from app.db.session import SessionLocal
from app.models import User

email = input("Email зарегистрированного пользователя для роли admin: ").strip().lower()
with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == email))
    if user is None or user.password_hash is None:
        raise SystemExit("Активная учётная запись не найдена")
    user.role = "admin"
    db.commit()
    print(f"Роль admin назначена локально: id={user.id}")
