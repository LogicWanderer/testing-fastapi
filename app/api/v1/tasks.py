from fastapi import APIRouter, Depends, status
from app.api.v1.deps import get_db, get_current_user, require_role
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.crud.task import create_task, get_task, list_tasks_for_user, list_all_tasks, update_task, delete_task
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.core.exceptions import AppHTTPException
from starlette.status import HTTP_404_NOT_FOUND, HTTP_403_FORBIDDEN

router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["tasks"]
)


@router.post("/", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
async def create(payload: TaskCreate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    task = await create_task(
        db,
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        due_date=payload.due_date
    )
    return task


@router.get("/", response_model=list[TaskOut])
async def list_tasks(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user), limit: int = 50, offset: int = 0):
    if current_user.role == "admin":
        tasks = await list_all_tasks(db, limit=limit, offset=offset)
    else:
        tasks = await list_tasks_for_user(db, user_id=current_user.id, limit=limit, offset=offset)
    return tasks


@router.get("/{task_id}", response_model=TaskOut)
async def read_task(task_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    task = await get_task(db, task_id)
    if not task:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="task_not_found",
            message="Task not found"
        )
    if current_user.role != "admin" and str(task.owner_id) != str(current_user.id):
        raise AppHTTPException(
            status_code=HTTP_403_FORBIDDEN,
            error_code="forbidden",
            message="Insufficient privileges"
        )
    return task


@router.put("/{task_id}", response_model=TaskOut)
async def replace_task(task_id: str, payload: TaskCreate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    task = await get_task(db, task_id)
    if not task:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="task_not_found",
            message="Task not found"
        )
    if current_user.role != "admin" and str(task.owner_id) != str(current_user.id):
        raise AppHTTPException(
            status_code=HTTP_403_FORBIDDEN,
            error_code="forbidden",
            message="Insufficient privileges"
        )
    changes = {
        "title": payload.title,
        "description": payload.description
    }
    task = await update_task(db, task, changes)
    return task


@router.patch("/{task_id}", response_model=TaskOut)
async def patch_task(task_id: str, payload: TaskUpdate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    task = await get_task(db, task_id)
    if not task:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="task_not_found",
            message="Task not found"
        )
    if current_user.role != "admin" and str(task.owner_id) != str(current_user.id):
        raise AppHTTPException(
            status_code=HTTP_403_FORBIDDEN,
            error_code="forbidden",
            message="Insufficient privileges"
        )
    changes = {k: v for k, v in payload.dict(exclude_unset=True).items()}
    task = await update_task(db, task, changes)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_task(task_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    task = await get_task(db, task_id)
    if not task:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="task_not_found",
            message="Task not found"
        )
    if current_user.role != "admin" and str(task.owner_id) != str(current_user.id):
        raise AppHTTPException(
            status_code=HTTP_403_FORBIDDEN,
            error_code="forbidden",
            message="Insufficient privileges"
        )
    await delete_task(db, task)
    return None
