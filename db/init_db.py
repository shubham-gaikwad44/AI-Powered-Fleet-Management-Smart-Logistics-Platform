import asyncio
from sqlalchemy import text
from db.session import async_engine, sync_engine
from db.models import Base
from api.logging_config import logger


async def init_async_db():
    """
    Creates PostGIS extension if available and creates all declarative database tables asynchronously.
    """
    logger.info("initializing_database_schema")
    async with async_engine.begin() as conn:
        try:
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            logger.info("postgis_extension_enabled")
        except Exception as e:
            logger.warning("postgis_extension_not_installed_or_skipped", error=str(e))

        await conn.run_sync(Base.metadata.create_all)
    logger.info("database_schema_initialized_successfully")


def init_sync_db():
    """
    Synchronous fallback database creation helper for seed scripts and CLI.
    """
    Base.metadata.create_all(bind=sync_engine)


if __name__ == "__main__":
    asyncio.run(init_async_db())
