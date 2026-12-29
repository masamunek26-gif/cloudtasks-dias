from getpass import getpass
from sqlalchemy import select
from app.db.session import SessionLocal
from app.models import User
from app.core.security import hash_password
from app.schemas.auth import RegisterInput

EMAIL = "student01@example.invalid"

with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == EMAIL))
    if user is None:
        raise SystemExit("Учебный профиль не найден; прежние строки не создаются автоматически")
    if user.password_hash is not None:
        raise SystemExit("Учебный профиль уже активирован; пароль этим скриптом не меняется")
    password = getpass("Новый пароль учебного профиля (15–128 символов): ")
    if password != getpass("Повторите пароль: "):
        raise SystemExit("Пароли различаются")
    data = RegisterInput(name=user.name, email=user.email, password=password)
    user.password_hash = hash_password(data.password.get_secret_value())
    db.commit()
    print(f"Учебный профиль активирован: id={user.id}. Владельцы задач сохранены.")
