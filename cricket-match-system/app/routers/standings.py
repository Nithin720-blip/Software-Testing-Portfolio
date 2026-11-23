from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.standings_schema import TournamentStandingsOut
from app.services.standings_calculator import StandingsCalculator

router = APIRouter(prefix="/api/tournaments/{tournament_id}/standings", tags=["Dynamic Tournament Standings & Points Table"])

@router.get("", response_model=TournamentStandingsOut)
def get_tournament_standings(tournament_id: int, db: Session = Depends(get_db)):
    """
    Computes and returns the live tournament points table with official T20 Net Run Rate (NRR).
    Zero redundant storage: recalculated on-the-fly directly from verified match results.
    """
    return StandingsCalculator.get_standings(db, tournament_id)
