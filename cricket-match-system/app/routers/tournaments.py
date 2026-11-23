from typing import List
from datetime import date
from pydantic import BaseModel, Field, ConfigDict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.tournament import Tournament, TournamentStatus
from app.models.user import UserRole
from app.services.auth_service import require_roles

router = APIRouter(prefix="/api/tournaments", tags=["Tournament Management"])

class TournamentCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    start_date: date
    end_date: date

class TournamentOut(BaseModel):
    id: int
    name: str
    start_date: date
    end_date: date
    status: TournamentStatus

    model_config = ConfigDict(from_attributes=True)

@router.post("", response_model=TournamentOut, status_code=status.HTTP_201_CREATED)
def create_tournament(
    req: TournamentCreate,
    db: Session = Depends(get_db),
    admin_user=Depends(require_roles(UserRole.ADMIN))
):
    if req.end_date < req.start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Tournament end_date cannot be earlier than start_date."
        )

    tournament = Tournament(
        name=req.name,
        start_date=req.start_date,
        end_date=req.end_date,
        status=TournamentStatus.UPCOMING
    )
    db.add(tournament)
    db.commit()
    db.refresh(tournament)
    return tournament

@router.get("", response_model=List[TournamentOut])
def list_tournaments(db: Session = Depends(get_db)):
    return db.query(Tournament).all()

@router.get("/{tournament_id}", response_model=TournamentOut)
def get_tournament(tournament_id: int, db: Session = Depends(get_db)):
    t = db.query(Tournament).filter_by(id=tournament_id).first()
    if not t:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tournament not found")
    return t
