from fastapi import APIRouter, Depends, status
from app.api.v1.deps import get_db, get_current_user, require_role
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.crud.user import get_user, create_user
from app.schemas.user import UserOut, UserUpdate
from app.db.models.user import User
from sqlalchemy import select
from app.core.exceptions import AppHTTPException
from starlette.status import HTTP_403_FORBIDDEN, HTTP_404_NOT_FOUND

router = APIRouter(
    prefix="/api/v1/users",
    tags=["users"]
)

@router.get("/", response_model=list[UserOut])
async def list_users(db: AsyncSession = Depends(get_db), _u = Depends(require_role("admin"))):
    q = await db.execute(select(User))
    users = q.scalars().all()
    return {"users": users}

@router.get("/me", response_model=UserOut)
async def read_me(current_user = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=UserOut)
async def read_user(user_id: str, db: AsyncSession = Depends(get_db), current_user = Depends(get_current_user)):
    user = await get_user(db, user_id)
    if not user:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="user_not_found",
            message="User not found"
        )
    if current_user.role != "admin" and str(current_user.id) != str(user.id):
        raise AppHTTPException(
            status_code=HTTP_403_FORBIDDEN,
            error_code="forbidden",
            message="Insufficient privileges"
        )
    return user

@router.patch("/{user_id}", response_model=UserOut)
async def patch_user(user_id: str, payload: UserUpdate, db: AsyncSession = Depends(get_db), current_user = Depends(get_current_user)):
    user = await get_user(db, user_id)
    if not user:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="user_not_found",
            message="User not found"
        )
    if current_user.role != "admin" and str(current_user.id) != str(user.id):
        raise AppHTTPException(
            status_code=HTTP_403_FORBIDDEN,
            error_code="forbidden",
            message="Insufficient privileges"
        )
    if payload.email:
        user.email = payload.email
    if payload.password:
        from app.core.security import get_password_hash
        user.hashed_password = get_password_hash(payload.password)
    if payload.is_active is not None and current_user.role == "admin":
        user.is_active = payload.is_active
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str, db: AsyncSession = Depends(get_db), _u=Depends(require_role("admin"))):
    user = await get_user(db, user_id)
    if not user:
        raise AppHTTPException(
            status_code=HTTP_404_NOT_FOUND,
            error_code="user_not_found",
            message="User not found"
        )
    await db.delete(user)
    await db.commit()
    return None
