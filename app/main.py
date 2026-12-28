from fastapi import FastAPI
from app.api.routes import router
from app.api.http_lab import router as http_lab_router
from app.api.tasks import router as tasks_router

app = FastAPI(title="CloudTasks", version="0.2.0")
app.include_router(router)
app.include_router(http_lab_router)
app.include_router(tasks_router)
