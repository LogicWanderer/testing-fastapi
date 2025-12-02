from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models.user import User
from app.core.security import get_password_hash, verify_password
from app.core.exceptions import AppHTTPException
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_404_NOT_FOUND, HTTP_409_CONFLICT

async def get_user_by_email(db: AsyncSession, email: str):
    q = await db.execute(select(User).where(User.email == email))
    return q.scalars().first()

async def get_user(db: AsyncSession, user_id):
    q = await db.execute(select(User).where(User.id == user_id))
    return q.scalars().first()

async def create_user(db: AsyncSession, email: str, password: str, role: str = "user"):
    existing = await get_user_by_email(db, email)
    if existing:
        raise AppHTTPException(
            status_code=HTTP_409_CONFLICT,
            error_code="emails_exists",
            message="Email already registered"
        )
    hashed = get_password_hash(password)
    user = User(
        email=email,
        hashed_password=hashed,
        role=role
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def authenticate_user(db: AsyncSession, email: str, password: str):
    user = await get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user