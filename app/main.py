from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from app.api.routes import router
from app.api.http_lab import router as http_lab_router
from app.api.tasks import router as tasks_router
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.validation_errors import safe_validation_handler

app = FastAPI(title="CloudTasks", version="0.3.1")
app.include_router(router)
app.include_router(http_lab_router)
app.include_router(tasks_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.add_exception_handler(RequestValidationError, safe_validation_handler)
