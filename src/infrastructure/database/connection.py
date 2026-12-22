from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.infrastructure.config.settings import settings
from src.infrastructure.logging.config import get_logger

logger = get_logger(__name__)


class BaseModel(DeclarativeBase):
    pass


class PostGresConnector:
    IS_SSL_MODE_SSL_RQUIRE = bool(settings.POSTGRES_SSLMODE) if "sslmode=require" else ""

    IS_CHANNEL_BINDING_REQUIRE = (
        bool(settings.POSTGRES_CHANNEL_BINDING) if "&channel_binding=require" else ""
    )

    QUERY_STRING_CONFIG = f"{IS_SSL_MODE_SSL_RQUIRE}${IS_CHANNEL_BINDING_REQUIRE}"

    CONNECTION_STRING = f"postgresql+asyncpg://{settings.POSTGRES_USERNAME}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DATABASE}?{QUERY_STRING_CONFIG}"

    def __init__(self):

        logger.info("✅ SQLALCHYMY Start initializing.")
        self.async_engine = create_async_engine(url=self.CONNECTION_STRING, echo=False)
        self.session_factory = async_sessionmaker(
            bind=self.async_engine, class_=AsyncSession, expire_on_commit=False
        )

    async def initilizeConnection(self):
        try:
            async with self.async_engine.connect() as connection:
                await connection.execute(text("SELECT 1"))

            logger.info("✅ Test postgres connection get successfully.")

        except Exception as e:
            logger.exception("⛔ Failed to start connecting with postgress database!")

            if self.async_engine is not None:
                await self.async_engine.dispose()
            raise e

    async def releaseAlchemyInstance(self):
        await self.async_engine.dispose()
        logger.info("🔚 SQLALCHYMY Released.")
