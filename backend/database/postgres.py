"""
PostgreSQL Database Connection
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
from typing import AsyncGenerator

from config import settings, logger

# Base para los modelos
Base = declarative_base()

# Engine
engine = None
async_session_maker = None


async def init_db():
    """Inicializar conexión a PostgreSQL"""
    global engine, async_session_maker
    
    try:
        # Crear engine asíncrono
        engine = create_async_engine(
            settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
            echo=settings.DEBUG,
            poolclass=NullPool if settings.ENVIRONMENT == "development" else None,
            pool_pre_ping=True
        )
        
        # Crear session maker
        async_session_maker = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
        
        # Crear tablas si no existen
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("PostgreSQL inicializado correctamente")
        
    except Exception as e:
        logger.error(f"Error inicializando PostgreSQL: {str(e)}")
        raise


async def close_db():
    """Cerrar conexión a PostgreSQL"""
    global engine
    
    if engine:
        await engine.dispose()
        logger.info("PostgreSQL conexión cerrada")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency para obtener sesión de base de datos
    
    Usage:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            ...
    
    Nota: Si la DB no está disponible, retorna None
    """
    if async_session_maker is None:
        # DB no disponible, retornar None
        yield None
        return
    
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


