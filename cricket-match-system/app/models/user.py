from datetime import datetime
import enum
from sqlalchemy import Column, Integer, String, DateTime, Enum
from app.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    SCORER = "SCORER"
    VIEWER = "VIEWER"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.VIEWER, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<User id={self.id} username='{self.username}' role='{self.role}'>"
