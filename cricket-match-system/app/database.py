import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.config import settings

logger = logging.getLogger("uvicorn.error")

Base = declarative_base()

def get_engine(db_url: str = None):
    url = db_url or settings.DATABASE_URL
    connect_args = {}
    
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        return create_engine(url, connect_args=connect_args)
    else:
        # MySQL Engine configuration
        return create_engine(
            url,
            pool_pre_ping=True,
            pool_recycle=3600,
            pool_size=10,
            max_overflow=20
        )

# Initialize primary engine with graceful fallback if MySQL is offline during local development
try:
    engine = get_engine(settings.DATABASE_URL)
    # Quick probe
    with engine.connect() as conn:
        logger.info("Successfully connected to primary MySQL database.")
except Exception as e:
    logger.warning(
        f"Primary database connection to MySQL failed ({e}). "
        f"Falling back to local SQLite engine ({settings.SQLITE_FALLBACK_URL}) for active workflow."
    )
    engine = get_engine(settings.SQLITE_FALLBACK_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Dependency injection helper for FastAPI routes."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db(target_engine=None):
    """Creates all tables defined across all models."""
    eng = target_engine or engine
    Base.metadata.create_all(bind=eng)
