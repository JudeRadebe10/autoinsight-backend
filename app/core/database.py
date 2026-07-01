import ssl
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# Build the database URL
database_url = settings.TIDB_DATABASE_URL

# Ensure the URL uses the async MySQL driver
if database_url.startswith("mysql://"):
    database_url = database_url.replace("mysql://", "mysql+aiomysql://", 1)
elif database_url.startswith("mysql+pymysql://"):
    database_url = database_url.replace("mysql+pymysql://", "mysql+aiomysql://", 1)

# TiDB Cloud requires SSL
ssl_ctx = ssl.create_default_context()

engine = create_async_engine(
    database_url,
    echo=False,
    pool_pre_ping=False,
    pool_recycle=300,
    pool_size=10,
    max_overflow=20,
    connect_args={"ssl": ssl_ctx},
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
