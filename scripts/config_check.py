import json
from app.core.config import get_settings

settings = get_settings()
print(json.dumps({"app_env": settings.app_env, "db_host": settings.db_host,
                  "db_port": settings.db_port, "db_user": settings.db_user,
                  "db_name": settings.db_name, "db_password_set": bool(settings.lab_db_password.get_secret_value()),
                  "auth_secret_set": bool(settings.auth_secret.get_secret_value())}, ensure_ascii=False, indent=2))
