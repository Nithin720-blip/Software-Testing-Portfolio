import enum
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class PlayerRole(str, enum.Enum):
    BATSMAN = "BATSMAN"
    BOWLER = "BOWLER"
    ALL_ROUNDER = "ALL_ROUNDER"
    WICKET_KEEPER = "WICKET_KEEPER"

class BattingStyle(str, enum.Enum):
    RIGHT_HAND = "RIGHT_HAND"
    LEFT_HAND = "LEFT_HAND"

class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(80), nullable=False)
    age = Column(Integer, nullable=False)
    role = Column(Enum(PlayerRole), nullable=False)
    batting_style = Column(Enum(BattingStyle), default=BattingStyle.RIGHT_HAND, nullable=False)
    bowling_style = Column(String(40), nullable=True)
    jersey_number = Column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint("team_id", "jersey_number", name="uq_team_jersey_number"),
        CheckConstraint("age >= 15 AND age <= 50", name="chk_player_age_bounds"),
        CheckConstraint("jersey_number >= 1 AND jersey_number <= 99", name="chk_player_jersey_bounds"),
    )

    # Relationships
    team = relationship("Team", back_populates="players")

    def __repr__(self):
        return f"<Player id={self.id} name='{self.name}' jersey={self.jersey_number} team_id={self.team_id}>"
