import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "Cricket Match Management System (T20)"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Security & JWT
    SECRET_KEY: str = "cricket-super-secret-testing-key-for-lab-exam-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    # Admin Seed Credentials
    ADMIN_USERNAME: str = "admin"
    ADMIN_EMAIL: str = "admin@crickettournament.org"
    ADMIN_PASSWORD: str = "Admin@Cricket2026!"

    # Database URLs
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/cricket_dev_db"
    SQLITE_FALLBACK_URL: str = "sqlite:///./cricket_dev.db"
    TEST_DATABASE_URL: str = "sqlite:///:memory:"

    # T20 Constants
    T20_TOTAL_OVERS: int = 20
    T20_MAX_LEGAL_BALLS: int = 120
    T20_MAX_BOWLER_OVERS: int = 4
    T20_MAX_BOWLER_LEGAL_BALLS: int = 24
    T20_LEGAL_BALLS_PER_OVER: int = 6
    T20_MAX_WICKETS: int = 10
    T20_MIN_SQUAD_SIZE: int = 11
    T20_MAX_SQUAD_SIZE: int = 18
    T20_PLAYING_XI_SIZE: int = 11

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
