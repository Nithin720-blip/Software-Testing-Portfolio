from typing import List, Optional
from pydantic import BaseModel, Field, model_validator
from app.models.scorecard import DismissalType

class DeliveryScoreRequest(BaseModel):
    bowler_id: int
    batsman_id: int
    runs_off_bat: int = Field(default=0, ge=0, le=6, description="Runs scored off the bat (0-6)")
    is_wide: bool = False
    is_no_ball: bool = False
    byes: int = Field(default=0, ge=0, le=4)
    leg_byes: int = Field(default=0, ge=0, le=4)
    is_wicket: bool = False
    dismissal_type: Optional[DismissalType] = DismissalType.NOT_OUT
    dismissed_player_id: Optional[int] = None

    @model_validator(mode="after")
    def validate_delivery_rules(self):
        # A ball cannot be both wide and no ball simultaneously in this model
        if self.is_wide and self.is_no_ball:
            raise ValueError("A single delivery cannot be scored as both Wide and No-Ball.")
        if self.is_wide and self.runs_off_bat > 0:
            raise ValueError("Runs off the bat cannot be awarded on a wide delivery.")
        if self.is_wicket:
            if not self.dismissed_player_id:
                self.dismissed_player_id = self.batsman_id
            if self.dismissal_type == DismissalType.NOT_OUT:
                raise ValueError("Must specify a valid dismissal type when is_wicket is True.")
        return self

class BatsmanStatsOut(BaseModel):
    player_id: int
    player_name: Optional[str] = None
    runs: int
    balls_faced: int
    fours: int
    sixes: int
    strike_rate: float
    dismissal_type: DismissalType
    dismissed_by: Optional[str] = None

class BowlerStatsOut(BaseModel):
    player_id: int
    player_name: Optional[str] = None
    overs: str
    legal_balls_bowled: int
    maiden_overs: int
    runs_conceded: int
    wickets: int
    wides: int
    no_balls: int
    economy_rate: float

class InningsOut(BaseModel):
    innings_number: int
    batting_team_id: int
    bowling_team_id: int
    total_runs: int
    wickets: int
    overs: str
    legal_balls_bowled: int
    extras: int
    wides: int
    no_balls: int
    byes: int
    leg_byes: int
    is_completed: bool
    batting_card: List[BatsmanStatsOut] = []
    bowling_card: List[BowlerStatsOut] = []

class MatchScorecardOut(BaseModel):
    match_id: int
    status: str
    result: Optional[str] = None
    innings_1: Optional[InningsOut] = None
    innings_2: Optional[InningsOut] = None
