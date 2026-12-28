from sqlalchemy import select, text
from app.db.session import SessionLocal
from app.models import Task

with SessionLocal() as db:
    print("Connection:", db.execute(text("SELECT current_database(), current_user")).one())
    for task in db.scalars(select(Task).order_by(Task.id)):
        print(task.id, task.title, task.status, task.owner_id, task.due_date)
