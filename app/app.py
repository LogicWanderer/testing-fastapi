from fastapi import FastAPI
from app.core.exceptions import AppHTTPException
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from app.api.v1 import auth, users, tasks

app = FastAPI(title="Taskboard")

@app.exception_handler(AppHTTPException)
async def app_exc_handler(request: Request, exc: AppHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail
    )

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)
