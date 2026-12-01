from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models.tournament import Tournament
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match, MatchStatus, MatchLineup, TossDecision
from app.models.user import UserRole
from app.schemas.match_schema import MatchCreate, MatchOut, MatchLineupOut, LineupSubmitRequest, TossRequest
from app.services.auth_service import require_roles
from app.services.match_state_machine import MatchStateMachine

router = APIRouter(prefix="/api/matches", tags=["T20 Match Management & Lifecycle"])

@router.post("", response_model=MatchOut, status_code=status.HTTP_201_CREATED)
def schedule_match(
    req: MatchCreate,
    db: Session = Depends(get_db),
    admin_user=Depends(require_roles(UserRole.ADMIN))
):
    tournament = db.query(Tournament).filter_by(id=req.tournament_id).first()
    if not tournament:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tournament not found.")

    team_a = db.query(Team).filter_by(id=req.team_a_id, tournament_id=req.tournament_id).first()
    team_b = db.query(Team).filter_by(id=req.team_b_id, tournament_id=req.tournament_id).first()
    if not team_a or not team_b:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or both participating teams do not exist in this tournament."
        )

    match_date = req.scheduled_at.date()
    if not tournament.start_date <= match_date <= tournament.end_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Match date must be between {tournament.start_date} and {tournament.end_date}, inclusive."
        )

    match = Match(
        tournament_id=req.tournament_id,
        team_a_id=req.team_a_id,
        team_b_id=req.team_b_id,
        venue=req.venue,
        scheduled_at=req.scheduled_at,
        status=MatchStatus.SCHEDULED
    )
    db.add(match)
    db.commit()
    db.refresh(match)
    return match

@router.get("", response_model=List[MatchOut])
def list_matches(db: Session = Depends(get_db)):
    return db.query(Match).all()

@router.get("/{match_id}", response_model=MatchOut)
def get_match(match_id: int, db: Session = Depends(get_db)):
    m = db.query(Match).filter_by(id=match_id).first()
    if not m:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")
    return m

@router.get("/{match_id}/lineup", response_model=List[MatchLineupOut])
def get_match_lineup(match_id: int, db: Session = Depends(get_db)):
    match = db.get(Match, match_id)
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")
    return match.lineups

@router.post("/{match_id}/lineup", status_code=status.HTTP_200_OK)
def submit_playing_xi(
    match_id: int,
    req: LineupSubmitRequest,
    db: Session = Depends(get_db),
    official_user=Depends(require_roles(UserRole.ADMIN, UserRole.SCORER))
):
    match = db.query(Match).filter_by(id=match_id).first()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    if match.status not in (MatchStatus.SCHEDULED, MatchStatus.LINEUP_SUBMITTED):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Lineup cannot be submitted for match in status '{match.status.value}'."
        )

    if req.team_id not in (match.team_a_id, match.team_b_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Team is not a participant in this match."
        )

    # 1. Eligibility Gate: Team squad must have at least 11 registered players
    squad_count = db.query(Player).filter_by(team_id=req.team_id).count()
    if squad_count < settings.T20_MIN_SQUAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Team squad has only {squad_count} players. Minimum {settings.T20_MIN_SQUAD_SIZE} players required before match selection."
        )

    # 2. Verify all 11 selected players belong to this team's squad
    player_ids = [p.player_id for p in req.players]
    verified_players = db.query(Player).filter(
        Player.id.in_(player_ids), Player.team_id == req.team_id
    ).all()
    if len(verified_players) != 11:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more selected players do not belong to this team's registered squad."
        )

    # 3. Clear any existing lineup for this team in this match
    db.query(MatchLineup).filter_by(match_id=match_id, team_id=req.team_id).delete()

    # 4. Insert nominated 11 players
    for p in req.players:
        lineup_entry = MatchLineup(
            match_id=match_id,
            team_id=req.team_id,
            player_id=p.player_id,
            is_captain=p.is_captain,
            is_wicket_keeper=p.is_wicket_keeper
        )
        db.add(lineup_entry)

    db.commit()

    # 5. Check if both teams have submitted Playing XIs
    count_a = db.query(MatchLineup).filter_by(match_id=match_id, team_id=match.team_a_id).count()
    count_b = db.query(MatchLineup).filter_by(match_id=match_id, team_id=match.team_b_id).count()

    if count_a == 11 and count_b == 11:
        match.status = MatchStatus.LINEUP_SUBMITTED
        db.commit()

    return {
        "match_id": match.id,
        "team_id": req.team_id,
        "status": match.status.value,
        "message": "Playing XI submitted successfully.",
        "team_a_lineup_complete": count_a == 11,
        "team_b_lineup_complete": count_b == 11
    }

@router.post("/{match_id}/toss", response_model=MatchOut)
def record_toss(
    match_id: int,
    req: TossRequest,
    db: Session = Depends(get_db),
    official_user=Depends(require_roles(UserRole.ADMIN, UserRole.SCORER))
):
    match = db.query(Match).filter_by(id=match_id).first()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    MatchStateMachine.assert_status(match, MatchStatus.LINEUP_SUBMITTED, "Record Toss")

    if req.toss_winner_id not in (match.team_a_id, match.team_b_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Toss winner must be one of the two participating teams."
        )

    match.toss_winner_id = req.toss_winner_id
    match.toss_decision = req.toss_decision
    MatchStateMachine.transition(match, MatchStatus.TOSS_DONE, reason="Toss Conducted")
    db.commit()
    db.refresh(match)
    return match

@router.post("/{match_id}/abandon", response_model=MatchOut)
def abandon_match(
    match_id: int,
    reason: str = "Match called off due to adverse conditions",
    db: Session = Depends(get_db),
    official_user=Depends(require_roles(UserRole.ADMIN, UserRole.SCORER))
):
    match = db.query(Match).filter_by(id=match_id).first()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    MatchStateMachine.transition(match, MatchStatus.ABANDONED, reason=reason)
    db.commit()
    db.refresh(match)
    return match
