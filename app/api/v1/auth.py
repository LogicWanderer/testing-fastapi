from fastapi import APIRouter, Depends, status
from app.db.crud.user import create_user, authenticate_user
from app.api.v1.deps import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserCreate, UserOut
from app.core.security import create_access_token
from datetime import timedelta
from app.config import settings
from app.core.exceptions import AppHTTPException
from starlette.status import HTTP_401_UNAUTHORIZED

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["auth"]
)

@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def signup(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    user = await create_user(db, payload.email, payload.password)
    return user

@router.post("/login")
async def login(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(db, payload.email, payload.password)
    if not user:
        raise AppHTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            error_code="invalid_credentials",
            message="Invalid email or password"
        )
    access = create_access_token(
        subject=str(user.id),
        role=user.role,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {
        "access_token": access,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES
    }
