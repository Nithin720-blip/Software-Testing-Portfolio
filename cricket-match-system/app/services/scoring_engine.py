from typing import Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.models.match import Match, MatchStatus
from app.models.scorecard import Innings, BatsmanStats, BowlerStats, DismissalType
from app.models.player import Player
from app.schemas.scorecard_schema import DeliveryScoreRequest
from app.services.match_state_machine import MatchStateMachine

class ScoringEngine:
    """
    T20 Cricket Scoring Rules Engine.
    Enforces:
    - Integer legal ball counts (0 to 120 balls).
    - Bowler 4-over maximum limit (24 legal balls).
    - Consecutive over prohibition (Bowler A cannot bowl over N+1 after over N).
    - Correct extras math (Wides & No-Balls add runs without incrementing legal balls).
    - Innings and match conclusion triggers.
    """

    @classmethod
    def record_delivery(cls, db: Session, match: Match, req: DeliveryScoreRequest) -> dict:
        # 1. State Guard
        if match.status not in (MatchStatus.INNINGS_1, MatchStatus.INNINGS_2):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot score deliveries on a match in state '{match.status.value}'. Match must be in 'INNINGS_1' or 'INNINGS_2'."
            )

        # 2. Identify active innings
        innings_num = 1 if match.status == MatchStatus.INNINGS_1 else 2
        innings = db.query(Innings).filter_by(match_id=match.id, innings_number=innings_num).first()
        if not innings or innings.is_completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Innings {innings_num} is not active or already closed."
            )

        # 3. Check Innings Ball Limit (Max 120 balls)
        if innings.legal_balls_bowled >= settings.T20_MAX_LEGAL_BALLS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Innings completed: Maximum quota of 20 overs (120 legal balls) already reached."
            )

        # 4. Check Innings Wickets Limit (Max 10 wickets)
        if innings.wickets >= settings.T20_MAX_WICKETS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Innings completed: All 10 wickets have already fallen (All Out)."
            )

        # 5. Bowler Record Retrieval or Creation
        bowler_stat = db.query(BowlerStats).filter_by(innings_id=innings.id, player_id=req.bowler_id).first()
        if not bowler_stat:
            bowler_stat = BowlerStats(innings_id=innings.id, player_id=req.bowler_id)
            db.add(bowler_stat)
            db.flush()

        # 6. Consecutive Over Prohibition
        # When an over begins (legal_balls_bowled % 6 == 0), the bowler cannot be the last_over_bowler_id
        is_over_start = (innings.legal_balls_bowled % settings.T20_LEGAL_BALLS_PER_OVER == 0)
        if is_over_start and innings.legal_balls_bowled > 0:
            if innings.last_over_bowler_id == req.bowler_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Rule Violation: Bowler (ID {req.bowler_id}) bowled the previous over and cannot bowl consecutive overs."
                )

        # 7. Bowler Quota Limit (Max 24 legal balls in T20)
        is_legal_ball = not (req.is_wide or req.is_no_ball)
        if is_legal_ball and bowler_stat.legal_balls_bowled >= settings.T20_MAX_BOWLER_LEGAL_BALLS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Rule Violation: Bowler has exhausted the maximum quota of 4 overs (24 legal balls)."
            )

        # 8. Batsman Record Retrieval or Creation
        batsman_stat = db.query(BatsmanStats).filter_by(innings_id=innings.id, player_id=req.batsman_id).first()
        if not batsman_stat:
            batsman_stat = BatsmanStats(innings_id=innings.id, player_id=req.batsman_id)
            db.add(batsman_stat)
            db.flush()

        # 9. Score Arithmetic
        extra_penalty_runs = 0
        if req.is_wide:
            extra_penalty_runs += 1
            innings.wides += 1
            bowler_stat.wides += 1
            bowler_stat.runs_conceded += 1
        elif req.is_no_ball:
            extra_penalty_runs += 1
            innings.no_balls += 1
            bowler_stat.no_balls += 1
            bowler_stat.runs_conceded += 1

        if req.byes > 0:
            innings.byes += req.byes
        if req.leg_byes > 0:
            innings.leg_byes += req.leg_byes

        # Runs from bat
        if req.runs_off_bat > 0:
            batsman_stat.runs += req.runs_off_bat
            bowler_stat.runs_conceded += req.runs_off_bat
            if req.runs_off_bat == 4:
                batsman_stat.fours += 1
            elif req.runs_off_bat == 6:
                batsman_stat.sixes += 1

        total_delivery_runs = req.runs_off_bat + extra_penalty_runs + req.byes + req.leg_byes
        innings.total_runs += total_delivery_runs

        # Increment ball counts if delivery was legal
        if is_legal_ball:
            innings.legal_balls_bowled += 1
            bowler_stat.legal_balls_bowled += 1
            batsman_stat.balls_faced += 1

            # Check if this delivery finishes an over
            if innings.legal_balls_bowled % settings.T20_LEGAL_BALLS_PER_OVER == 0:
                innings.last_over_bowler_id = req.bowler_id

        # 10. Process Dismissal (Wicket)
        if req.is_wicket:
            innings.wickets += 1
            # Bowler gets wicket credit unless Run Out
            if req.dismissal_type != DismissalType.RUN_OUT:
                bowler_stat.wickets += 1
                batsman_stat.dismissed_by_bowler_id = req.bowler_id

            dismissed_stat = batsman_stat
            if req.dismissed_player_id and req.dismissed_player_id != req.batsman_id:
                dismissed_stat = db.query(BatsmanStats).filter_by(
                    innings_id=innings.id, player_id=req.dismissed_player_id
                ).first()
                if not dismissed_stat:
                    dismissed_stat = BatsmanStats(
                        innings_id=innings.id, player_id=req.dismissed_player_id
                    )
                    db.add(dismissed_stat)
            if dismissed_stat:
                dismissed_stat.dismissal_type = req.dismissal_type

        # 11. Check Innings Closure & Match Conclusion Conditions
        cls._evaluate_innings_and_match_state(db, match, innings)

        db.commit()
        return {
            "match_id": match.id,
            "status": match.status.value,
            "innings_number": innings.innings_number,
            "score": f"{innings.total_runs}/{innings.wickets}",
            "overs": innings.overs_display,
            "legal_balls": innings.legal_balls_bowled,
            "result": match.result_description
        }

    @classmethod
    def _evaluate_innings_and_match_state(cls, db: Session, match: Match, innings: Innings):
        innings_all_out = (innings.wickets >= settings.T20_MAX_WICKETS)
        innings_overs_done = (innings.legal_balls_bowled >= settings.T20_MAX_LEGAL_BALLS)

        # Innings 1 evaluation
        if innings.innings_number == 1:
            if innings_all_out or innings_overs_done:
                innings.is_completed = True
                MatchStateMachine.transition(match, MatchStatus.INNINGS_BREAK, reason="1st Innings Completed")
            return

        # Innings 2 evaluation (Target Chasing)
        inn1 = db.query(Innings).filter_by(match_id=match.id, innings_number=1).first()
        target = inn1.total_runs + 1 if inn1 else 1

        # Decision 1: Target reached by chasing team -> Win by wickets
        if innings.total_runs >= target:
            innings.is_completed = True
            wickets_in_hand = settings.T20_MAX_WICKETS - innings.wickets
            match.winner_team_id = innings.batting_team_id
            reason = f"Team won by {wickets_in_hand} wickets (Target {target} reached)."
            MatchStateMachine.transition(match, MatchStatus.COMPLETED, reason=reason)
            return

        # Decision 2: 2nd innings ended (all out or 20 overs finished)
        if innings_all_out or innings_overs_done:
            innings.is_completed = True
            if innings.total_runs < inn1.total_runs:
                # Defending team wins by run difference
                run_diff = inn1.total_runs - innings.total_runs
                match.winner_team_id = inn1.batting_team_id
                reason = f"Team won by {run_diff} runs."
                MatchStateMachine.transition(match, MatchStatus.COMPLETED, reason=reason)
            elif innings.total_runs == inn1.total_runs:
                # Tied match
                match.winner_team_id = None
                reason = f"Match tied (Scores level at {innings.total_runs})."
                MatchStateMachine.transition(match, MatchStatus.TIED, reason=reason)
