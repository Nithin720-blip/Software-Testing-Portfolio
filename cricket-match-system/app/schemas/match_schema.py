from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, model_validator, ConfigDict
from app.models.match import MatchStatus, TossDecision

class MatchCreate(BaseModel):
    tournament_id: int
    team_a_id: int
    team_b_id: int
    venue: str = Field(..., min_length=3, max_length=100)
    scheduled_at: datetime

    @model_validator(mode="after")
    def check_distinct_teams(self):
        if self.team_a_id == self.team_b_id:
            raise ValueError("Team A and Team B must be distinct teams. A team cannot play against itself.")
        return self

class LineupPlayerItem(BaseModel):
    player_id: int
    is_captain: bool = False
    is_wicket_keeper: bool = False

class MatchLineupOut(LineupPlayerItem):
    team_id: int

    model_config = ConfigDict(from_attributes=True)

class LineupSubmitRequest(BaseModel):
    team_id: int
    players: List[LineupPlayerItem] = Field(..., description="Exactly 11 nominated players")

    @model_validator(mode="after")
    def validate_playing_xi(self):
        players = self.players
        if len(players) != 11:
            raise ValueError(f"Playing XI must contain exactly 11 players (received {len(players)}).")
        
        player_ids = [p.player_id for p in players]
        if len(set(player_ids)) != 11:
            raise ValueError("Playing XI cannot contain duplicate players.")

        captains = [p for p in players if p.is_captain]
        if len(captains) != 1:
            raise ValueError(f"Playing XI must designate exactly 1 Captain (found {len(captains)}).")

        keepers = [p for p in players if p.is_wicket_keeper]
        if len(keepers) < 1:
            raise ValueError("Playing XI must nominate at least 1 Wicket Keeper.")

        return self

class TossRequest(BaseModel):
    toss_winner_id: int
    toss_decision: TossDecision

class MatchOut(BaseModel):
    id: int
    tournament_id: int
    team_a_id: int
    team_b_id: int
    venue: str
    scheduled_at: datetime
    status: MatchStatus
    toss_winner_id: Optional[int] = None
    toss_decision: Optional[TossDecision] = None
    winner_team_id: Optional[int] = None
    result_description: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
