from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import User


async def init_db() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    settings = get_settings()
    async with SessionLocal() as session:
        result = await session.execute(
            select(User).where(User.email == settings.DEFAULT_USER_EMAIL)
        )
        if result.scalar_one_or_none() is None:
            session.add(
                User(
                    email=settings.DEFAULT_USER_EMAIL,
                    hashed_password=get_password_hash(settings.DEFAULT_USER_PASSWORD),
                    is_active=True,
                )
            )
            await session.commit()
