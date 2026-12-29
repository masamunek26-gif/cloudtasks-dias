from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models import Task, User
from app.schemas.task import TaskInput


def ensure_task_access(task: Task, user: User) -> None:
    if user.role != "admin" and task.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Task access forbidden")


def find_task(db: Session, task_id: int, user: User) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    ensure_task_access(task, user)
    return task


def list_tasks(db: Session, status: str | None, user: User):
    query = select(Task).order_by(Task.id)
    if user.role != "admin":
        query = query.where(Task.owner_id == user.id)
    if status is not None:
        query = query.where(Task.status == status)
    return db.scalars(query).all()


def commit_change(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Data violates database constraints") from None


def create_task(db: Session, payload: TaskInput, user: User) -> Task:
    task = Task(**payload.model_dump(), owner_id=user.id)
    db.add(task)
    commit_change(db)
    db.refresh(task)
    return task


def replace_task(db: Session, task_id: int, payload: TaskInput, user: User) -> Task:
    task = find_task(db, task_id, user)
    for field, value in payload.model_dump().items():
        setattr(task, field, value)
    task.updated_at = datetime.now(timezone.utc)
    commit_change(db)
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, user: User) -> None:
    task = find_task(db, task_id, user)
    db.delete(task)
    commit_change(db)
