from sqlalchemy import select
from app.db.session import SessionLocal
from app.models import User
from app.services.tasks import DEMO_EMAIL

with SessionLocal() as db:
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is None:
        user = User(name="Учебный пользователь", email=DEMO_EMAIL)
        db.add(user)
        db.commit()
        db.refresh(user)
    print(f"Учебный профиль подготовлен: id={user.id}; вход пока не реализован")
