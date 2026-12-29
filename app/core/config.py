from functools import lru_cache
from pathlib import Path
import os
from typing import Literal
from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, frozen=True)
    app_env: Literal["development", "staging", "production"] = Field(default="development", alias="APP_ENV")
    db_host: str = Field(default="127.0.0.1", alias="DB_HOST", min_length=1)
    db_port: int = Field(default=5432, alias="DB_PORT", ge=1, le=65535)
    db_user: str = Field(default="cloudtasks", alias="DB_USER", min_length=1)
    db_name: str = Field(default="cloudtasks", alias="DB_NAME", min_length=1)
    lab_db_password: SecretStr = Field(alias="LAB_DB_PASSWORD", min_length=1)
    auth_secret: SecretStr = Field(alias="AUTH_SECRET", min_length=1)

    @field_validator("db_host", "db_user", "db_name")
    @classmethod
    def clean_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Параметр не должен быть пустым")
        return value

    @field_validator("auth_secret")
    @classmethod
    def check_secret(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value().encode("utf-8")) < 32:
            raise ValueError("Ключ должен содержать не менее 32 байт")
        return value


def load_settings(env_file: Path | None = None, environ: dict[str, str] | None = None) -> Settings:
    # Прямой путь к проекту, без поиска .env в родительских каталогах.
    file = PROJECT_ROOT / ".env" if env_file is None else env_file
    local = dotenv_values(file, encoding="utf-8", interpolate=False) if file.is_file() else {}
    process = os.environ if environ is None else environ
    names = [field.alias for field in Settings.model_fields.values()]
    # Переменные процесса имеют приоритет, в том числе явно пустые.
    values = {name: process[name] if name in process else local[name]
              for name in names if name in process or name in local}
    try:
        return Settings.model_validate(values)
    except ValidationError as exc:
        fields = sorted({str(e["loc"][0]) for e in exc.errors(include_input=False, include_context=False)})
        raise RuntimeError("Некорректная конфигурация: " + ", ".join(fields)) from None


@lru_cache
def get_settings() -> Settings:
    return load_settings()
