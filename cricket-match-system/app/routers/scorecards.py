from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.match import Match, MatchStatus, TossDecision
from app.models.scorecard import Innings, BatsmanStats, BowlerStats
from app.models.player import Player
from app.models.user import UserRole
from app.schemas.scorecard_schema import (
    DeliveryScoreRequest, MatchScorecardOut, InningsOut, BatsmanStatsOut, BowlerStatsOut
)
from app.services.auth_service import require_roles
from app.services.match_state_machine import MatchStateMachine
from app.services.scoring_engine import ScoringEngine

router = APIRouter(prefix="/api/matches/{match_id}", tags=["Scorecard & Live Scoring Engine"])

@router.post("/innings/start", response_model=MatchScorecardOut)
def start_innings(
    match_id: int,
    db: Session = Depends(get_db),
    official_user=Depends(require_roles(UserRole.ADMIN, UserRole.SCORER))
):
    """Initializes innings 1 (from TOSS_DONE) or innings 2 (from INNINGS_BREAK)."""
    match = db.query(Match).filter_by(id=match_id).first()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    if match.status == MatchStatus.TOSS_DONE:
        # Start Innings 1
        toss_winner = match.toss_winner_id
        other_team = match.team_b_id if toss_winner == match.team_a_id else match.team_a_id

        if match.toss_decision == TossDecision.BAT:
            batting_team_id = toss_winner
            bowling_team_id = other_team
        else:
            batting_team_id = other_team
            bowling_team_id = toss_winner

        existing_inn1 = db.query(Innings).filter_by(match_id=match_id, innings_number=1).first()
        if not existing_inn1:
            inn1 = Innings(
                match_id=match_id,
                innings_number=1,
                batting_team_id=batting_team_id,
                bowling_team_id=bowling_team_id
            )
            db.add(inn1)

        MatchStateMachine.transition(match, MatchStatus.INNINGS_1, reason="1st Innings in progress")
        db.commit()

    elif match.status == MatchStatus.INNINGS_BREAK:
        # Start Innings 2
        inn1 = db.query(Innings).filter_by(match_id=match_id, innings_number=1).first()
        if not inn1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Innings 1 record missing.")

        existing_inn2 = db.query(Innings).filter_by(match_id=match_id, innings_number=2).first()
        if not existing_inn2:
            inn2 = Innings(
                match_id=match_id,
                innings_number=2,
                batting_team_id=inn1.bowling_team_id,
                bowling_team_id=inn1.batting_team_id
            )
            db.add(inn2)

        MatchStateMachine.transition(match, MatchStatus.INNINGS_2, reason="2nd Innings in progress")
        db.commit()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot start innings from match state '{match.status.value}'. Must be 'TOSS_DONE' or 'INNINGS_BREAK'."
        )

    return get_scorecard(match_id, db)

@router.post("/score/delivery")
def score_delivery(
    match_id: int,
    req: DeliveryScoreRequest,
    db: Session = Depends(get_db),
    official_user=Depends(require_roles(UserRole.ADMIN, UserRole.SCORER))
):
    match = db.query(Match).filter_by(id=match_id).first()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    return ScoringEngine.record_delivery(db, match, req)

@router.get("/scorecard", response_model=MatchScorecardOut)
def get_scorecard(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Match).filter_by(id=match_id).first()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    innings_list = db.query(Innings).filter_by(match_id=match_id).order_by(Innings.innings_number).all()
    inn1_out = None
    inn2_out = None

    for inn in innings_list:
        batsmen = db.query(BatsmanStats).filter_by(innings_id=inn.id).all()
        batting_card = []
        for b in batsmen:
            p = db.query(Player).filter_by(id=b.player_id).first()
            bowler_name = None
            if b.dismissed_by_bowler_id:
                bp = db.query(Player).filter_by(id=b.dismissed_by_bowler_id).first()
                if bp:
                    bowler_name = bp.name

            batting_card.append(BatsmanStatsOut(
                player_id=b.player_id,
                player_name=p.name if p else f"Player {b.player_id}",
                runs=b.runs,
                balls_faced=b.balls_faced,
                fours=b.fours,
                sixes=b.sixes,
                strike_rate=b.strike_rate,
                dismissal_type=b.dismissal_type,
                dismissed_by=bowler_name
            ))

        bowlers = db.query(BowlerStats).filter_by(innings_id=inn.id).all()
        bowling_card = []
        for bw in bowlers:
            p = db.query(Player).filter_by(id=bw.player_id).first()
            bowling_card.append(BowlerStatsOut(
                player_id=bw.player_id,
                player_name=p.name if p else f"Bowler {bw.player_id}",
                overs=bw.overs_display,
                legal_balls_bowled=bw.legal_balls_bowled,
                maiden_overs=bw.maiden_overs,
                runs_conceded=bw.runs_conceded,
                wickets=bw.wickets,
                wides=bw.wides,
                no_balls=bw.no_balls,
                economy_rate=bw.economy_rate
            ))

        formatted_inn = InningsOut(
            innings_number=inn.innings_number,
            batting_team_id=inn.batting_team_id,
            bowling_team_id=inn.bowling_team_id,
            total_runs=inn.total_runs,
            wickets=inn.wickets,
            overs=inn.overs_display,
            legal_balls_bowled=inn.legal_balls_bowled,
            extras=inn.total_extras,
            wides=inn.wides,
            no_balls=inn.no_balls,
            byes=inn.byes,
            leg_byes=inn.leg_byes,
            is_completed=inn.is_completed,
            batting_card=batting_card,
            bowling_card=bowling_card
        )

        if inn.innings_number == 1:
            inn1_out = formatted_inn
        else:
            inn2_out = formatted_inn

    return MatchScorecardOut(
        match_id=match.id,
        status=match.status.value,
        result=match.result_description,
        innings_1=inn1_out,
        innings_2=inn2_out
    )
