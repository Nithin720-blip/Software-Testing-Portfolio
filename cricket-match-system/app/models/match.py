from datetime import datetime
import enum
from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class MatchStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    LINEUP_SUBMITTED = "LINEUP_SUBMITTED"
    TOSS_DONE = "TOSS_DONE"
    INNINGS_1 = "INNINGS_1"
    INNINGS_BREAK = "INNINGS_BREAK"
    INNINGS_2 = "INNINGS_2"
    COMPLETED = "COMPLETED"
    TIED = "TIED"
    ABANDONED = "ABANDONED"

class TossDecision(str, enum.Enum):
    BAT = "BAT"
    BOWL = "BOWL"

class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id", ondelete="CASCADE"), nullable=False)
    team_a_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    team_b_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    venue = Column(String(100), nullable=False)
    scheduled_at = Column(DateTime, nullable=False)
    toss_winner_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    toss_decision = Column(Enum(TossDecision), nullable=True)
    status = Column(Enum(MatchStatus), default=MatchStatus.SCHEDULED, nullable=False)
    winner_team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    result_description = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    tournament = relationship("Tournament", back_populates="matches")
    team_a = relationship("Team", foreign_keys=[team_a_id])
    team_b = relationship("Team", foreign_keys=[team_b_id])
    toss_winner = relationship("Team", foreign_keys=[toss_winner_id])
    winner_team = relationship("Team", foreign_keys=[winner_team_id])
    lineups = relationship("MatchLineup", back_populates="match", cascade="all, delete-orphan")
    innings = relationship("Innings", back_populates="match", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Match id={self.id} {self.team_a_id} vs {self.team_b_id} status='{self.status}'>"

class MatchLineup(Base):
    __tablename__ = "match_lineups"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    match_id = Column(Integer, ForeignKey("matches.id", ondelete="CASCADE"), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id", ondelete="CASCADE"), nullable=False)
    is_captain = Column(Boolean, default=False, nullable=False)
    is_wicket_keeper = Column(Boolean, default=False, nullable=False)

    __table_args__ = (
        UniqueConstraint("match_id", "player_id", name="uq_match_player_lineup"),
    )

    match = relationship("Match", back_populates="lineups")
    player = relationship("Player")
    team = relationship("Team")

    def __repr__(self):
        return f"<Lineup match={self.match_id} player={self.player_id} captain={self.is_captain} wk={self.is_wicket_keeper}>"
