from fastapi import Depends, Header
from app.db.session import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Request
from app.core.exceptions import AppHTTPException
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN
from app.core.security import decode_access_token
from app.db.crud.user import get_user

async def get_db() -> AsyncSession:
    async for s in get_async_session():
        yield s

async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)):
    auth: str | None = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise AppHTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            error_code="auth_required",
            message="Missing auth token"
        )
    token = auth.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise AppHTTPException(
                status_code=HTTP_401_UNAUTHORIZED,
                error_code="invalid_token",
                message="Token missing subject"
            )
    except Exception:
        raise AppHTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            error_code="invalid_token",
            message="Invalid token"
        )
    user = await get_user(db, user_id)
    if not user:
        raise AppHTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            error_code="user_not_found",
            message="User not found"
        )
    return user

def require_role(role: str):
    async def inner(user=Depends(get_current_user)):
        if user.role != role:
            raise AppHTTPException(
                status_code=HTTP_403_FORBIDDEN,
                error_code="forbidden",
                message="Insufficient privileges"
            )
        return user
    return inner
