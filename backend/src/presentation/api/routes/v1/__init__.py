from fastapi import APIRouter

from src.presentation.api.routes.v1.chats import router as chats_router
from src.presentation.api.routes.v1.files import files_router
from src.presentation.api.routes.v1.interactions import router as interactions_router
from src.presentation.api.routes.v1.recommendations import router as recommendations_router
from src.presentation.api.routes.v1.users.auth import router as auth_router
from src.presentation.api.routes.v1.users.profile import router as profile_router
from src.presentation.api.routes.v1.users.token import router as token_router

v1_router = APIRouter(prefix="/v1")
v1_router.include_router(auth_router)
v1_router.include_router(profile_router)
v1_router.include_router(token_router)
v1_router.include_router(chats_router)
v1_router.include_router(files_router)
v1_router.include_router(interactions_router)
v1_router.include_router(recommendations_router)
