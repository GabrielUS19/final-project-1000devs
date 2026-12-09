import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.dependencies import get_db
from app.core.config import get_settings
from app.core.security import create_access_token, get_password_hash
from app.db.base import Base
from app.main import app
from app.models import User


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        settings = get_settings()
        session.add(User(email=settings.DEFAULT_USER_EMAIL, hashed_password=get_password_hash(settings.DEFAULT_USER_PASSWORD), is_active=True))
        await session.commit()
        yield session
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def auth_headers():
    settings = get_settings()
    return {"Authorization": f"Bearer {create_access_token(settings.DEFAULT_USER_EMAIL)}"}
