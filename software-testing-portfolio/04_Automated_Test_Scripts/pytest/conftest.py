import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.config import settings

# Dedicated in-memory SQLite engine for automated testing
# Configured with StaticPool so all connections share the same in-memory DB during a test session
TEST_ENGINE = create_engine(
    settings.TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Session-level fixture: builds tables on the isolated test engine, drops at session end."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    yield
    Base.metadata.drop_all(bind=TEST_ENGINE)

@pytest.fixture(scope="function")
def db_session():
    """
    Function-level fixture: wraps each test in a dedicated transaction.
    Rolls back at the end of each test, guaranteeing zero state contamination.
    """
    connection = TEST_ENGINE.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client_override(db_session):
    """
    Provides FastAPI dependency override helper.
    Ensures any API call made in tests talks exclusively to the test database session.
    """
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass
    return _override_get_db
