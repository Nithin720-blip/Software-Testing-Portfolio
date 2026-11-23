import re
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict

class TeamCreate(BaseModel):
    tournament_id: int
    name: str = Field(..., min_length=3, max_length=60, description="Full team name")
    short_code: str = Field(..., description="Exactly 3 uppercase letters (e.g. 'CSK', 'RCB')")
    home_ground: str = Field(..., min_length=3, max_length=100)

    @field_validator("short_code")
    @classmethod
    def validate_short_code(cls, v: str) -> str:
        if not re.fullmatch(r"^[A-Z]{3}$", v):
            raise ValueError("Team short code must consist of exactly 3 uppercase alphabetic characters (e.g. 'CSK', 'MI').")
        return v


class TeamOut(BaseModel):
    id: int
    tournament_id: int
    name: str
    short_code: str
    home_ground: str
    squad_count: int = 0
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
