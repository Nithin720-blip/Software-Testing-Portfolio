from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(60), nullable=False)
    short_code = Column(String(3), nullable=False)
    home_ground = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Unique short_code and name per tournament
    __table_args__ = (
        UniqueConstraint("tournament_id", "short_code", name="uq_team_tournament_short_code"),
        UniqueConstraint("tournament_id", "name", name="uq_team_tournament_name"),
    )

    # Relationships
    tournament = relationship("Tournament", back_populates="teams")
    players = relationship("Player", back_populates="team", cascade="all, delete-orphan")

    @property
    def squad_count(self) -> int:
        return len(self.players) if self.players else 0

    def __repr__(self):
        return f"<Team id={self.id} name='{self.name}' code='{self.short_code}'>"
