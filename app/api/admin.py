from fastapi import APIRouter
from sqlalchemy import select
from app.api.dependencies import DB, AdminUser
from app.models import User
from app.schemas.auth import UserOut

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/users", response_model=list[UserOut])
def list_users(db: DB, admin: AdminUser):
    return db.scalars(select(User).order_by(User.id)).all()
