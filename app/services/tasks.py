from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models import Task, User
from app.schemas.task import TaskInput

DEMO_EMAIL = "student01@example.invalid"

def find_task(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

def list_tasks(db: Session, status: str | None):
    query = select(Task).order_by(Task.id)
    if status is not None:
        query = query.where(Task.status == status)
    return db.scalars(query).all()

def commit_change(db: Session):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Data violates database constraints") from None

def create_task(db: Session, payload: TaskInput) -> Task:
    owner = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if owner is None:
        raise HTTPException(status_code=503, detail="Demo profile missing: run prepare_demo")
    task = Task(**payload.model_dump(), owner_id=owner.id)
    db.add(task)
    commit_change(db)
    db.refresh(task)
    return task

def replace_task(db: Session, task_id: int, payload: TaskInput) -> Task:
    task = find_task(db, task_id)
    for field, value in payload.model_dump().items():
        setattr(task, field, value)
    task.updated_at = datetime.now(timezone.utc)
    commit_change(db)
    db.refresh(task)
    return task

def delete_task(db: Session, task_id: int) -> None:
    task = find_task(db, task_id)
    db.delete(task)
    commit_change(db)
