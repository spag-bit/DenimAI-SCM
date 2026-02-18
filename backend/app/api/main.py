from fastapi import APIRouter

from app.api.routes import items, private, utils
from app.core.config import settings
from app.modules.auth.routes import router as auth_router
from app.modules.users.routes import admin_router as admin_users_router
from app.modules.users.routes import router as users_router
from app.modules.roles.routes import router as roles_router
from app.modules.factories.routes import router as factories_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(admin_users_router)
api_router.include_router(roles_router)
api_router.include_router(factories_router)
api_router.include_router(utils.router)
api_router.include_router(items.router)


if settings.ENVIRONMENT == "local":
    api_router.include_router(private.router)
