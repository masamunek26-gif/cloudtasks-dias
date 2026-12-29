import os
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

SECRET = os.environ.get("AUTH_SECRET", "")
if len(SECRET.encode("utf-8")) < 32:
    raise RuntimeError("Задайте случайный AUTH_SECRET не менее 32 байт в терминале запуска")
ALGORITHM = "HS256"
ISSUER = "CloudTasks"
AUDIENCE = "CloudTasks API"
TOKEN_MINUTES = 30
password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash("dummy-value-not-a-user-password")


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, stored_hash: str | None) -> bool:
    try:
        matches = password_hasher.verify(password, stored_hash or DUMMY_HASH)
    except (ValueError, UnknownHashError):
        return False
    return stored_hash is not None and matches


def create_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "iat": now,
                       "exp": now + timedelta(minutes=TOKEN_MINUTES),
                       "iss": ISSUER, "aud": AUDIENCE}, SECRET, algorithm=ALGORITHM)


def token_user_id(token: str) -> int:
    payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM],
                         issuer=ISSUER, audience=AUDIENCE,
                         options={"require": ["sub", "iat", "exp", "iss", "aud"]})
    subject = payload["sub"]
    if not isinstance(subject, str) or not subject.isascii() or not subject.isdecimal():
        raise ValueError("Invalid subject")
    user_id = int(subject)
    if not 0 < user_id <= 2147483647:
        raise ValueError("Invalid subject")
    return user_id
