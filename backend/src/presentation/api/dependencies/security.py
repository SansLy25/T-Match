import logging
from typing import Annotated

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.application.interfaces.token_service import TokenService
from src.domain.user.value_objects.user_id import UserId

logger = logging.getLogger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


@inject
async def get_current_user_id(
    token_service: FromDishka[TokenService],
    auth: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UserId:
    if auth is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    user_id = token_service.verify_access_token(auth.credentials)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    return user_id


CurrentUserId = Annotated[UserId, Depends(get_current_user_id)]
