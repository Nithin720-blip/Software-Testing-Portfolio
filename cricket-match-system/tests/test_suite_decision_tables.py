import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from app.config import settings
from app.seed_admin import seed_admin
from app.models.tournament import Tournament
from app.models.team import Team
from app.models.player import Player, PlayerRole
from app.models.match import Match, MatchStatus, TossDecision
from app.models.scorecard import Innings
from app.schemas.scorecard_schema import DeliveryScoreRequest
from app.services.scoring_engine import ScoringEngine
from app.services.standings_calculator import StandingsCalculator

@pytest.fixture
def client(db_session, client_override):
    app.dependency_overrides[get_db] = client_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def setup_two_teams_and_match(db):
    t = Tournament(name="DTT Tournament", start_date=datetime.now().date(), end_date=datetime.now().date())
    db.add(t)
    db.flush()

    team_a = Team(tournament_id=t.id, name="Royal Challengers", short_code="RCB", home_ground="Chinnaswamy")
    team_b = Team(tournament_id=t.id, name="Kolkata Knights", short_code="KKR", home_ground="Eden Gardens")
    db.add_all([team_a, team_b])
    db.flush()

    players_a = [Player(team_id=team_a.id, name=f"RCB {i}", age=25, role=PlayerRole.BATSMAN, jersey_number=i) for i in range(1, 12)]
    players_b = [Player(team_id=team_b.id, name=f"KKR {i}", age=25, role=PlayerRole.BOWLER, jersey_number=i) for i in range(1, 12)]
    db.add_all(players_a + players_b)
    db.flush()

    match = Match(
        tournament_id=t.id,
        team_a_id=team_a.id,
        team_b_id=team_b.id,
        venue="Chinnaswamy",
        scheduled_at=datetime.now(),
        status=MatchStatus.INNINGS_1,
        toss_winner_id=team_a.id,
        toss_decision=TossDecision.BAT
    )
    db.add(match)
    db.flush()

    inn1 = Innings(match_id=match.id, innings_number=1, batting_team_id=team_a.id, bowling_team_id=team_b.id)
    db.add(inn1)
    db.commit()
    return t, match, team_a, team_b, players_a, players_b

# ==============================================================================
# DECISION TABLE TEST 1: SECOND INNINGS TARGET CHASE WIN (BY WICKETS)
# ==============================================================================
def test_dt_chasing_target_reached_win(db_session):
    t, match, team_a, team_b, players_a, players_b = setup_two_teams_and_match(db_session)
    inn1 = db_session.query(Innings).filter_by(match_id=match.id, innings_number=1).first()
    inn1.total_runs = 20  # Innings 1 set target of 21 runs
    inn1.is_completed = True

    match.status = MatchStatus.INNINGS_2
    inn2 = Innings(match_id=match.id, innings_number=2, batting_team_id=team_b.id, bowling_team_id=team_a.id)
    db_session.add(inn2)
    db_session.commit()

    # Chasing team scores 21 runs off first ball (say 4 sixes or sequential deliveries)
    # Deliveries: 3 sixes (18 runs) then 1 four (22 runs -> target 21 exceeded!)
    bowler = players_a[0]
    batsman = players_b[0]
    ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(bowler_id=bowler.id, batsman_id=batsman.id, runs_off_bat=6))
    ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(bowler_id=bowler.id, batsman_id=batsman.id, runs_off_bat=6))
    ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(bowler_id=bowler.id, batsman_id=batsman.id, runs_off_bat=6))
    res = ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(bowler_id=bowler.id, batsman_id=batsman.id, runs_off_bat=4))

    assert match.status == MatchStatus.COMPLETED
    assert match.winner_team_id == team_b.id
    assert "won by 10 wickets" in match.result_description

# ==============================================================================
# DECISION TABLE TEST 2: DEFENDING TEAM WINS BY RUNS (ALL OUT BEFORE TARGET)
# ==============================================================================
def test_dt_defending_team_wins_all_out(db_session):
    t, match, team_a, team_b, players_a, players_b = setup_two_teams_and_match(db_session)
    inn1 = db_session.query(Innings).filter_by(match_id=match.id, innings_number=1).first()
    inn1.total_runs = 50  # Target 51
    inn1.is_completed = True

    match.status = MatchStatus.INNINGS_2
    inn2 = Innings(match_id=match.id, innings_number=2, batting_team_id=team_b.id, bowling_team_id=team_a.id)
    db_session.add(inn2)
    db_session.commit()

    bowler_1 = players_a[0]
    bowler_2 = players_a[1]
    # Over 1: Bowler 1 takes 6 wickets (Balls 1-6)
    for i in range(6):
        batsman = players_b[i]
        ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(
            bowler_id=bowler_1.id,
            batsman_id=batsman.id,
            runs_off_bat=0,
            is_wicket=True,
            dismissal_type="BOWLED"
        ))

    # Over 2: Bowler 2 takes remaining 4 wickets (Balls 7-10, All Out!)
    for i in range(6, 10):
        batsman = players_b[i]
        ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(
            bowler_id=bowler_2.id,
            batsman_id=batsman.id,
            runs_off_bat=0,
            is_wicket=True,
            dismissal_type="BOWLED"
        ))


    assert match.status == MatchStatus.COMPLETED
    assert match.winner_team_id == team_a.id
    assert "won by 50 runs" in match.result_description

# ==============================================================================
# DECISION TABLE TEST 3: DYNAMIC STANDINGS CALCULATION & NRR VERIFICATION
# ==============================================================================
def test_dt_standings_and_nrr_calculation(db_session):
    t, match, team_a, team_b, players_a, players_b = setup_two_teams_and_match(db_session)
    inn1 = db_session.query(Innings).filter_by(match_id=match.id, innings_number=1).first()
    inn1.total_runs = 100
    inn1.legal_balls_bowled = 120
    inn1.is_completed = True

    match.status = MatchStatus.COMPLETED
    match.winner_team_id = team_a.id
    match.result_description = "Team Alpha won by 20 runs"

    inn2 = Innings(
        match_id=match.id,
        innings_number=2,
        batting_team_id=team_b.id,
        bowling_team_id=team_a.id,
        total_runs=80,
        legal_balls_bowled=120,
        is_completed=True
    )
    db_session.add(inn2)
    db_session.commit()

    standings = StandingsCalculator.get_standings(db_session, t.id)
    assert len(standings.standings) == 2

    rank_1 = standings.standings[0]
    rank_2 = standings.standings[1]

    # Winner gets 2 points, positive NRR
    assert rank_1.team_id == team_a.id
    assert rank_1.points == 2
    assert rank_1.won == 1
    assert rank_1.net_run_rate > 0.0

    # Loser gets 0 points, negative NRR
    assert rank_2.team_id == team_b.id
    assert rank_2.points == 0
    assert rank_2.lost == 1
    assert rank_2.net_run_rate < 0.0
