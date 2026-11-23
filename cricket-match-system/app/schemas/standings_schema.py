from typing import List
from pydantic import BaseModel

class TeamStandingOut(BaseModel):
    rank: int
    team_id: int
    team_name: str
    short_code: str
    played: int
    won: int
    lost: int
    tied: int
    no_result: int
    points: int
    net_run_rate: float

class TournamentStandingsOut(BaseModel):
    tournament_id: int
    tournament_name: str
    standings: List[TeamStandingOut] = []
