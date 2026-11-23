from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.team import Team
from app.models.tournament import Tournament
from app.models.user import UserRole
from app.schemas.team_schema import TeamCreate, TeamOut
from app.services.auth_service import require_roles

router = APIRouter(prefix="/api/teams", tags=["Team Management"])

@router.post("", response_model=TeamOut, status_code=status.HTTP_201_CREATED)
def create_team(
    req: TeamCreate,
    db: Session = Depends(get_db),
    admin_user=Depends(require_roles(UserRole.ADMIN))
):
    tournament = db.query(Tournament).filter_by(id=req.tournament_id).first()
    if not tournament:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target tournament not found.")

    # Unique check for short_code and name in tournament
    existing_code = db.query(Team).filter_by(tournament_id=req.tournament_id, short_code=req.short_code).first()
    if existing_code:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Team with short code '{req.short_code}' already exists in this tournament."
        )

    existing_name = db.query(Team).filter_by(tournament_id=req.tournament_id, name=req.name).first()
    if existing_name:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Team with name '{req.name}' already exists in this tournament."
        )

    # Initial squad size is 0 (gradual squad building)
    team = Team(
        tournament_id=req.tournament_id,
        name=req.name,
        short_code=req.short_code,
        home_ground=req.home_ground
    )
    db.add(team)
    db.commit()
    db.refresh(team)
    return team

@router.get("", response_model=List[TeamOut])
def list_teams(db: Session = Depends(get_db)):
    return db.query(Team).all()

@router.get("/{team_id}", response_model=TeamOut)
def get_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Team).filter_by(id=team_id).first()
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found.")
    return team
