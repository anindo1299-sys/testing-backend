import ssl
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from .config import get_settings


BASE_DIR = Path(__file__).resolve().parent.parent
ca_path = BASE_DIR / "isrgrootx1.pem"

def _build_ssl_context() -> ssl.SSLContext:
    if ca_path.exists():
        return ssl.create_default_context(cafile=str(ca_path))
    return ssl.create_default_context()


engine = create_async_engine(get_settings().DATABASE_URL, echo=True,
                             pool_pre_ping=True, connect_args={"ssl": _build_ssl_context()},)


AsyncSessionFactory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def get_session():
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise