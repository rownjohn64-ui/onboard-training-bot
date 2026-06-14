from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from core.config import config
from core.logging import logger

# Создаем движок
engine = create_async_engine(
    config.DATABASE_URL,
    echo=True if config.LOG_LEVEL == "DEBUG" else False
)

# Создаем фабрику сессий
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def get_db():
    """Генератор для получения сессии БД"""
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    """Инициализация базы данных (создание таблиц)"""
    from .models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("База данных инициализирована")