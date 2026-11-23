import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from app.models.match import Match, MatchStatus, TossDecision
from app.models.tournament import Tournament
from app.models.team import Team
from app.models.player import Player, PlayerRole, BattingStyle
from app.models.scorecard import Innings, DismissalType
from app.schemas.scorecard_schema import DeliveryScoreRequest
from app.services.scoring_engine import ScoringEngine

@pytest.fixture
def client(db_session, client_override):
    app.dependency_overrides[get_db] = client_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def setup_match_environment(db):
    """Helper to set up tournament, 2 teams, and 11 players each."""
    t = Tournament(name="Test Cup", start_date=datetime.now().date(), end_date=datetime.now().date())
    db.add(t)
    db.flush()

    team_a = Team(tournament_id=t.id, name="Team Alpha", short_code="TMA", home_ground="Ground A")
    team_b = Team(tournament_id=t.id, name="Team Bravo", short_code="TMB", home_ground="Ground B")
    db.add_all([team_a, team_b])
    db.flush()

    players_a = []
    players_b = []
    for i in range(1, 12):
        pa = Player(team_id=team_a.id, name=f"Alpha Player {i}", age=25, role=PlayerRole.BATSMAN, jersey_number=i)
        pb = Player(team_id=team_b.id, name=f"Bravo Player {i}", age=25, role=PlayerRole.BOWLER, jersey_number=i)
        players_a.append(pa)
        players_b.append(pb)
    db.add_all(players_a + players_b)
    db.flush()

    match = Match(
        tournament_id=t.id,
        team_a_id=team_a.id,
        team_b_id=team_b.id,
        venue="Ground A",
        scheduled_at=datetime.now(),
        status=MatchStatus.INNINGS_1,
        toss_winner_id=team_a.id,
        toss_decision=TossDecision.BAT
    )
    db.add(match)
    db.flush()

    inn1 = Innings(
        match_id=match.id,
        innings_number=1,
        batting_team_id=team_a.id,
        bowling_team_id=team_b.id
    )
    db.add(inn1)
    db.commit()
    return match, team_a, team_b, players_a, players_b

def test_prevent_consecutive_overs_same_bowler(db_session):
    """Decision Table / State Rule: Bowler who bowled over 1 cannot bowl over 2."""
    match, team_a, team_b, players_a, players_b = setup_match_environment(db_session)
    bowler_1 = players_b[0]
    bowler_2 = players_b[1]
    batsman = players_a[0]

    # Bowl over 1 (6 legal deliveries) with bowler_1
    for _ in range(6):
        req = DeliveryScoreRequest(
            bowler_id=bowler_1.id,
            batsman_id=batsman.id,
            runs_off_bat=1
        )
        res = ScoringEngine.record_delivery(db_session, match, req)

    inn = db_session.query(Innings).filter_by(match_id=match.id, innings_number=1).first()
    assert inn.legal_balls_bowled == 6
    assert inn.last_over_bowler_id == bowler_1.id

    # Attempt to bowl 1st ball of over 2 with bowler_1 -> Must raise 400
    with pytest.raises(Exception) as exc_info:
        req_illegal = DeliveryScoreRequest(
            bowler_id=bowler_1.id,
            batsman_id=batsman.id,
            runs_off_bat=0
        )
        ScoringEngine.record_delivery(db_session, match, req_illegal)
    assert "cannot bowl consecutive overs" in str(exc_info.value.detail)

    # Bowling with bowler_2 must succeed
    req_legal = DeliveryScoreRequest(
        bowler_id=bowler_2.id,
        batsman_id=batsman.id,
        runs_off_bat=0
    )
    res_legal = ScoringEngine.record_delivery(db_session, match, req_legal)
    assert res_legal["legal_balls"] == 7

def test_bowler_max_24_balls_quota(db_session):
    """BVA Test: Bowler quota capped at 24 legal balls (4 overs). 25th ball rejected."""
    match, team_a, team_b, players_a, players_b = setup_match_environment(db_session)
    bowler_1 = players_b[0]
    bowler_2 = players_b[1]
    batsman = players_a[0]

    # Alternate 4 overs for bowler_1 (Overs 1, 3, 5, 7) and 3 overs for bowler_2 (Overs 2, 4, 6)
    for over in range(1, 8):
        current_bowler = bowler_1 if over % 2 == 1 else bowler_2
        for _ in range(6):
            req = DeliveryScoreRequest(
                bowler_id=current_bowler.id,
                batsman_id=batsman.id,
                runs_off_bat=0
            )
            ScoringEngine.record_delivery(db_session, match, req)

    # bowler_1 has bowled 4 overs = 24 balls.
    # Now over 8 starts (bowler_2 bowled over 7, but here over 7 was bowler_1).
    # Over 8 is bowled by bowler_2.
    for _ in range(6):
        ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(
            bowler_id=bowler_2.id, batsman_id=batsman.id, runs_off_bat=0
        ))

    # At over 9, bowler_1 has 24 balls bowled. Attempting another ball should be rejected!
    with pytest.raises(Exception) as exc_info:
        ScoringEngine.record_delivery(db_session, match, DeliveryScoreRequest(
            bowler_id=bowler_1.id, batsman_id=batsman.id, runs_off_bat=0
        ))
    assert "maximum quota of 4 overs (24 legal balls)" in str(exc_info.value.detail)
