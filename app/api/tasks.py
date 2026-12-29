from typing import Literal
from fastapi import APIRouter, Path, Response
from app.api.dependencies import CurrentUser, DB
from app.schemas.task import TaskInput, TaskOut
from app.services import tasks as service

router = APIRouter(prefix="/tasks", tags=["Tasks"])
not_found = {
    401: {"description": "Требуется аутентификация"},
    403: {"description": "Доступ к чужой задаче запрещён"},
    404: {"description": "Задача не найдена"},
}


@router.get("", response_model=list[TaskOut], responses={401: {"description": "Требуется аутентификация"}})
def list_tasks(
    db: DB,
    user: CurrentUser,
    status: Literal["new", "in_progress", "done"] | None = None,
):
    return service.list_tasks(db, status, user)


@router.post(
    "",
    response_model=TaskOut,
    status_code=201,
    responses={401: {"description": "Требуется аутентификация"}},
)
def create_task(payload: TaskInput, db: DB, user: CurrentUser):
    return service.create_task(db, payload, user)


@router.get("/{task_id}", response_model=TaskOut, responses=not_found)
def get_task(db: DB, user: CurrentUser, task_id: int = Path(gt=0)):
    return service.find_task(db, task_id, user)


@router.put("/{task_id}", response_model=TaskOut, responses=not_found)
def replace_task(payload: TaskInput, db: DB, user: CurrentUser, task_id: int = Path(gt=0)):
    return service.replace_task(db, task_id, payload, user)


@router.delete("/{task_id}", status_code=204, responses=not_found)
def delete_task(db: DB, user: CurrentUser, task_id: int = Path(gt=0)):
    service.delete_task(db, task_id, user)
    return Response(status_code=204)
