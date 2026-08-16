import logging
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

logger = logging.getLogger("skillswap.database")
logging.basicConfig(level=logging.INFO)

db_url = settings.DATABASE_URL
engine = None

if db_url and db_url.startswith("postgresql"):
    try:
        # Test connection with a short timeout
        test_engine = create_engine(
            db_url,
            connect_args={"connect_timeout": 3},
            pool_pre_ping=True
        )
        with test_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        engine = test_engine
        logger.info("Successfully connected to PostgreSQL database.")
    except Exception as e:
        logger.warning(
            f"PostgreSQL connection to '{db_url}' failed: {e}. "
            "Falling back to local SQLite database (skillswap.db) for development."
        )
        db_url = "sqlite:///./skillswap.db"
        engine = create_engine(db_url, connect_args={"check_same_thread": False})
else:
    if not db_url or db_url.startswith("sqlite"):
        db_url = db_url or "sqlite:///./skillswap.db"
        engine = create_engine(db_url, connect_args={"check_same_thread": False})
    else:
        engine = create_engine(db_url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator:
    """FastAPI dependency yielding database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
