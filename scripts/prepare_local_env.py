from getpass import getpass
from pathlib import Path
import os
from dotenv import set_key
from app.core.config import PROJECT_ROOT, Settings

path = PROJECT_ROOT / ".env"
if path.exists():
    raise SystemExit(".env уже существует; проверьте его без перезаписи")
values = {"APP_ENV": "development", "DB_HOST": os.environ.get("DB_HOST", "127.0.0.1"),
          "DB_PORT": os.environ.get("DB_PORT", "5432"), "DB_USER": os.environ.get("DB_USER", "cloudtasks"),
          "DB_NAME": os.environ.get("DB_NAME", "cloudtasks")}
values["LAB_DB_PASSWORD"] = getpass("Прежний пароль учебной БД: ")
values["AUTH_SECRET"] = getpass("Прежний ключ JWT из занятия 18: ")
# Проверка до создания файла; выводим только имена полей при отказе.
from pydantic import ValidationError
try:
    Settings.model_validate(values)
except ValidationError as exc:
    fields = sorted({str(e["loc"][0]) for e in exc.errors(include_input=False, include_context=False)})
    raise SystemExit("Некорректная конфигурация: " + ", ".join(fields)) from None
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
os.close(fd)
for name, value in values.items():
    set_key(path, name, value, quote_mode="always", encoding="utf-8")
print(".env создан; секреты не выводятся. Проверьте исключение из Git.")
