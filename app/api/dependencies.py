from typing import Annotated
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import token_user_id
from app.models import User

DB = Annotated[Session, Depends(get_db)]
bearer = HTTPBearer(auto_error=False)
Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]


def unauthorized():
    return HTTPException(status_code=401, detail="Invalid or missing credentials",
                         headers={"WWW-Authenticate": "Bearer"})


def get_current_user(credentials: Credentials, db: DB) -> User:
    if credentials is None:
        raise unauthorized()
    try:
        user_id = token_user_id(credentials.credentials)
    except (InvalidTokenError, ValueError):
        raise unauthorized() from None
    user = db.get(User, user_id)
    if user is None or user.password_hash is None:
        raise unauthorized()
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

AdminUser = Annotated[User, Depends(require_admin)]
