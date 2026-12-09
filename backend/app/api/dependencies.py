from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.security import decode_access_token
from app.db.session import SessionLocal
from app.models import User
from app.services.agent_service import AgentService
from app.services.docs_service import DocsService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_db():
    async with SessionLocal() as session:
        yield session

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[AsyncSession, Depends(get_db)]) -> User:
    try:
        payload = decode_access_token(token)
        email = payload.get("sub")
        if not email:
            raise ValueError("Missing subject")
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
    user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
    return user

@lru_cache
def _get_cached_docs_service(settings_id: int) -> DocsService:
    return DocsService(config=get_settings())

@lru_cache
def _get_cached_agent_service(settings_id: int) -> AgentService:
    settings = get_settings()
    return AgentService(settings=settings, docs_service=_get_cached_docs_service(settings_id))

def get_docs_service(settings: Settings = Depends(get_settings)) -> DocsService:
    return _get_cached_docs_service(id(settings))

def get_agent_service(settings: Settings = Depends(get_settings)) -> AgentService:
    return _get_cached_agent_service(id(settings))
