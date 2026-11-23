import enum
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Boolean, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class DismissalType(str, enum.Enum):
    NOT_OUT = "NOT_OUT"
    BOWLED = "BOWLED"
    CAUGHT = "CAUGHT"
    LBW = "LBW"
    RUN_OUT = "RUN_OUT"
    STUMPED = "STUMPED"
    HIT_WICKET = "HIT_WICKET"

class Innings(Base):
    __tablename__ = "innings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    match_id = Column(Integer, ForeignKey("matches.id", ondelete="CASCADE"), nullable=False)
    innings_number = Column(Integer, nullable=False)  # 1 or 2
    batting_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    bowling_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    total_runs = Column(Integer, default=0, nullable=False)
    wickets = Column(Integer, default=0, nullable=False)
    legal_balls_bowled = Column(Integer, default=0, nullable=False)  # Range: [0, 120] in T20
    
    # Consecutive over constraint tracking
    last_over_bowler_id = Column(Integer, ForeignKey("players.id"), nullable=True)
    current_bowler_id = Column(Integer, ForeignKey("players.id"), nullable=True)
    
    # Extras tracking
    byes = Column(Integer, default=0, nullable=False)
    leg_byes = Column(Integer, default=0, nullable=False)
    wides = Column(Integer, default=0, nullable=False)
    no_balls = Column(Integer, default=0, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)

    __table_args__ = (
        CheckConstraint("innings_number IN (1, 2)", name="chk_innings_number"),
        CheckConstraint("wickets >= 0 AND wickets <= 10", name="chk_innings_wickets_cap"),
        CheckConstraint("legal_balls_bowled >= 0 AND legal_balls_bowled <= 120", name="chk_innings_legal_balls_cap"),
        UniqueConstraint("match_id", "innings_number", name="uq_match_innings_number"),
    )

    # Relationships
    match = relationship("Match", back_populates="innings")
    batting_team = relationship("Team", foreign_keys=[batting_team_id])
    bowling_team = relationship("Team", foreign_keys=[bowling_team_id])
    last_over_bowler = relationship("Player", foreign_keys=[last_over_bowler_id])
    current_bowler = relationship("Player", foreign_keys=[current_bowler_id])
    batsman_stats = relationship("BatsmanStats", back_populates="innings", cascade="all, delete-orphan")
    bowler_stats = relationship("BowlerStats", back_populates="innings", cascade="all, delete-orphan")

    @property
    def overs_display(self) -> str:
        """Returns standard cricket over notation (e.g. 19.5 or 20.0)."""
        return f"{self.legal_balls_bowled // 6}.{self.legal_balls_bowled % 6}"

    @property
    def total_extras(self) -> int:
        return self.byes + self.leg_byes + self.wides + self.no_balls

    def __repr__(self):
        return f"<Innings id={self.id} match={self.match_id} num={self.innings_number} score={self.total_runs}/{self.wickets} balls={self.legal_balls_bowled}>"

class BatsmanStats(Base):
    __tablename__ = "batsman_stats"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    innings_id = Column(Integer, ForeignKey("innings.id", ondelete="CASCADE"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id", ondelete="CASCADE"), nullable=False)
    runs = Column(Integer, default=0, nullable=False)
    balls_faced = Column(Integer, default=0, nullable=False)
    fours = Column(Integer, default=0, nullable=False)
    sixes = Column(Integer, default=0, nullable=False)
    dismissal_type = Column(Enum(DismissalType), default=DismissalType.NOT_OUT, nullable=False)
    dismissed_by_bowler_id = Column(Integer, ForeignKey("players.id"), nullable=True)

    __table_args__ = (
        UniqueConstraint("innings_id", "player_id", name="uq_innings_batsman"),
        CheckConstraint("runs >= 0", name="chk_batsman_runs_positive"),
        CheckConstraint("balls_faced >= 0", name="chk_batsman_balls_positive"),
    )

    innings = relationship("Innings", back_populates="batsman_stats")
    player = relationship("Player", foreign_keys=[player_id])
    dismissed_by = relationship("Player", foreign_keys=[dismissed_by_bowler_id])

    @property
    def strike_rate(self) -> float:
        if self.balls_faced == 0:
            return 0.0
        return round((self.runs / self.balls_faced) * 100.0, 2)

    def __repr__(self):
        return f"<BatsmanStats id={self.id} player={self.player_id} {self.runs}({self.balls_faced})>"

class BowlerStats(Base):
    __tablename__ = "bowler_stats"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    innings_id = Column(Integer, ForeignKey("innings.id", ondelete="CASCADE"), nullable=False)
    player_id = Column(Integer, ForeignKey("players.id", ondelete="CASCADE"), nullable=False)
    legal_balls_bowled = Column(Integer, default=0, nullable=False)  # Range: [0, 24] in T20 (4 overs max)
    maiden_overs = Column(Integer, default=0, nullable=False)
    runs_conceded = Column(Integer, default=0, nullable=False)
    wickets = Column(Integer, default=0, nullable=False)
    wides = Column(Integer, default=0, nullable=False)
    no_balls = Column(Integer, default=0, nullable=False)

    __table_args__ = (
        UniqueConstraint("innings_id", "player_id", name="uq_innings_bowler"),
        CheckConstraint("legal_balls_bowled >= 0 AND legal_balls_bowled <= 24", name="chk_bowler_legal_balls_cap"),
        CheckConstraint("runs_conceded >= 0", name="chk_bowler_runs_positive"),
        CheckConstraint("wickets >= 0 AND wickets <= 10", name="chk_bowler_wickets_cap"),
    )

    innings = relationship("Innings", back_populates="bowler_stats")
    player = relationship("Player", foreign_keys=[player_id])

    @property
    def overs_display(self) -> str:
        """Returns standard bowler overs notation (e.g. 3.4 or 4.0)."""
        return f"{self.legal_balls_bowled // 6}.{self.legal_balls_bowled % 6}"

    @property
    def economy_rate(self) -> float:
        if self.legal_balls_bowled == 0:
            return 0.0
        overs_float = self.legal_balls_bowled / 6.0
        return round(self.runs_conceded / overs_float, 2)

    def __repr__(self):
        return f"<BowlerStats id={self.id} player={self.player_id} balls={self.legal_balls_bowled} wkts={self.wickets} runs={self.runs_conceded}>"
