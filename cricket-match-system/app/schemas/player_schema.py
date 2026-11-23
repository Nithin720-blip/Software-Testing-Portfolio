from typing import Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict
from app.models.player import PlayerRole, BattingStyle

class PlayerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    age: int = Field(..., ge=15, le=50, description="Player age must be between 15 and 50 inclusive")
    role: PlayerRole
    batting_style: BattingStyle = BattingStyle.RIGHT_HAND
    bowling_style: Optional[str] = Field(None, max_length=40)
    jersey_number: int = Field(..., ge=1, le=99, description="Jersey number must be between 1 and 99 inclusive")

class PlayerOut(BaseModel):
    id: int
    team_id: int
    name: str
    age: int
    role: PlayerRole
    batting_style: BattingStyle
    bowling_style: Optional[str]
    jersey_number: int

    model_config = ConfigDict(from_attributes=True)
