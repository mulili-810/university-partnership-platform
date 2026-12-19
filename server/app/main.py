"""FastAPI 应用入口。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import notifications
from .api import achievements, admin, applications, auth, health, organizations, resources, search, users
from .config import settings
from .core.exceptions import register_exception_handlers

app = FastAPI(title=settings.app_name, version=settings.version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(notifications.router)
app.include_router(users.router)
app.include_router(organizations.router)
app.include_router(resources.router)
app.include_router(achievements.router)
app.include_router(applications.router)
app.include_router(search.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"code": 0, "msg": settings.app_name, "data": {"docs": "/docs"}}
