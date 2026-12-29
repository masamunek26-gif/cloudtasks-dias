from fastapi import APIRouter, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.api.dependencies import DB, CurrentUser, unauthorized
from app.core.security import hash_password, verify_password, create_token
from app.models import User
from app.schemas.auth import RegisterInput, LoginInput, UserOut, TokenOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: RegisterInput, db: DB):
    user = User(name=payload.name, email=payload.email, role="user",
                password_hash=hash_password(payload.password.get_secret_value()))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if getattr(error.orig, "sqlstate", None) == "23505":
            raise HTTPException(status_code=409, detail="Email already registered") from None
        raise HTTPException(status_code=409, detail="Data violates database constraints") from None
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(payload: LoginInput, db: DB, response: Response):
    user = db.scalar(select(User).where(User.email == payload.email))
    stored_hash = user.password_hash if user is not None else None
    if not verify_password(payload.password.get_secret_value(), stored_hash):
        raise unauthorized()
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return TokenOut(access_token=create_token(user.id))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user
