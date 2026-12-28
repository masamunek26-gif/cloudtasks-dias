from itertools import count
from typing import Literal
from fastapi import APIRouter, HTTPException, Path, Response
from app.schemas.task import TaskInput, TaskOut

router = APIRouter(prefix="/tasks", tags=["Tasks"])
tasks: dict[int, TaskOut] = {}
task_ids = count(1)
not_found = {404: {"description": "Задача не найдена"}}


def find_task(task_id: int) -> TaskOut:
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]


@router.get("", response_model=list[TaskOut])
def list_tasks(status: Literal["new", "in_progress", "done"] | None = None):
    items = list(tasks.values())
    if status is not None:
        items = [task for task in items if task.status == status]
    return items


@router.post("", response_model=TaskOut, status_code=201)
def create_task(payload: TaskInput):
    task = TaskOut(id=next(task_ids), **payload.model_dump())
    tasks[task.id] = task
    return task


@router.get("/{task_id}", response_model=TaskOut, responses=not_found)
def read_task(task_id: int = Path(gt=0)):
    return find_task(task_id)


@router.put("/{task_id}", response_model=TaskOut, responses=not_found)
def replace_task(payload: TaskInput, task_id: int = Path(gt=0)):
    find_task(task_id)
    task = TaskOut(id=task_id, **payload.model_dump())
    tasks[task_id] = task
    return task


@router.delete("/{task_id}", status_code=204, response_class=Response, responses=not_found)
def delete_task(task_id: int = Path(gt=0)) -> Response:
    find_task(task_id)
    del tasks[task_id]
    return Response(status_code=204)