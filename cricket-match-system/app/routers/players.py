from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models.team import Team
from app.models.player import Player
from app.models.user import UserRole
from app.schemas.player_schema import PlayerCreate, PlayerOut
from app.services.auth_service import require_roles

router = APIRouter(prefix="/api/teams/{team_id}/players", tags=["Player Management & Squad Building"])

@router.post("", response_model=PlayerOut, status_code=status.HTTP_201_CREATED)
def register_player_in_squad(
    team_id: int,
    req: PlayerCreate,
    db: Session = Depends(get_db),
    admin_user=Depends(require_roles(UserRole.ADMIN))
):
    team = db.query(Team).filter_by(id=team_id).first()
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found.")

    # 1. Enforce squad maximum ceiling (Max 18 players)
    current_count = db.query(Player).filter_by(team_id=team_id).count()
    if current_count >= settings.T20_MAX_SQUAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Squad capacity reached: Team already has {current_count} registered players (Maximum allowed: {settings.T20_MAX_SQUAD_SIZE})."
        )

    # 2. Enforce unique jersey number within team
    duplicate_jersey = db.query(Player).filter_by(team_id=team_id, jersey_number=req.jersey_number).first()
    if duplicate_jersey:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Jersey number {req.jersey_number} is already assigned to {duplicate_jersey.name} in this team."
        )

    player = Player(
        team_id=team_id,
        name=req.name,
        age=req.age,
        role=req.role,
        batting_style=req.batting_style,
        bowling_style=req.bowling_style,
        jersey_number=req.jersey_number
    )
    db.add(player)
    db.commit()
    db.refresh(player)
    return player

@router.get("", response_model=List[PlayerOut])
def list_squad_players(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Team).filter_by(id=team_id).first()
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found.")
    return db.query(Player).filter_by(team_id=team_id).all()
