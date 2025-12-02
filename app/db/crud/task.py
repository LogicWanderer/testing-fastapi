from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.db.models import Task
from app.core.exceptions import AppHTTPException
from starlette.status import HTTP_404_NOT_FOUND

async def create_task(db: AsyncSession, owner_id, title, description=None, due_date=None):
    task = Task(
        title=title,
        description=description,
        owner_id=owner_id,
        due_date=due_date
    )
    db.add(task)
    await db.commit()
    await db.refresh(task) #* Gets back the latest state of the task
    return task

async def get_task(db: AsyncSession, task_id):
    q = await db.execute(select(Task).where(Task.id == task_id))
    return q.scalars().first()

async def list_tasks_for_user(db: AsyncSession, user_id, limit: int = 50, offset: int = 0):
    q = await db.execute(select(Task).where(Task.owner_id == user_id).limit(limit).offset(offset))
    return q.scalars().all()

async def list_all_tasks(db: AsyncSession, limit: int = 50, offset: int = 0):
    q = await db.execute(select(Task).limit(limit).offset(offset))
    return q.scalars().all()

async def update_task(db: AsyncSession, task: Task, changes: dict):
    for k, v in changes.items():
        setattr(task, k, v)
    db.add(task) #? Why add? Can't just editing and commiting work?
    await db.commit()
    await db.refresh(task)
    return task

async def delete_task(db: AsyncSession, task: Task):
    await db.delete(task)
    await db.commit()
