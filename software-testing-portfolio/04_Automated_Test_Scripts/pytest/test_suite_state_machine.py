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
from app.services.match_state_machine import MatchStateMachine

@pytest.fixture
def client(db_session, client_override):
    app.dependency_overrides[get_db] = client_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def admin_headers(client, db_session):
    seed_admin(db=db_session)
    res = client.post("/api/auth/login", json={
        "username_or_email": settings.ADMIN_USERNAME,
        "password": settings.ADMIN_PASSWORD
    })
    return {"Authorization": f"Bearer {res.json()['access_token']}"}

def setup_match(db):
    t = Tournament(name="STT Cup", start_date=datetime.now().date(), end_date=datetime.now().date())
    db.add(t)
    db.flush()
    t1 = Team(tournament_id=t.id, name="Team 1", short_code="TM1", home_ground="G1")
    t2 = Team(tournament_id=t.id, name="Team 2", short_code="TM2", home_ground="G2")
    db.add_all([t1, t2])
    db.flush()

    for i in range(1, 12):
        db.add(Player(team_id=t1.id, name=f"P1_{i}", age=25, role=PlayerRole.BATSMAN, jersey_number=i))
        db.add(Player(team_id=t2.id, name=f"P2_{i}", age=25, role=PlayerRole.BOWLER, jersey_number=i))
    db.flush()

    m = Match(tournament_id=t.id, team_a_id=t1.id, team_b_id=t2.id, venue="G1", scheduled_at=datetime.now())
    db.add(m)
    db.commit()
    return m, t1, t2

# ==============================================================================
# STATE TRANSITION HAPPY PATH: FULL LIFECYCLE
# ==============================================================================
def test_stt_happy_path_lifecycle(client, admin_headers, db_session):
    match, t1, t2 = setup_match(db_session)
    assert match.status == MatchStatus.SCHEDULED

    # 1. Submit Lineup for Team 1
    p1_ids = [p.id for p in db_session.query(Player).filter_by(team_id=t1.id).all()]
    lineup_payload_1 = {
        "team_id": t1.id,
        "players": [{"player_id": pid, "is_captain": (idx == 0), "is_wicket_keeper": (idx == 1)} for idx, pid in enumerate(p1_ids)]
    }
    res_l1 = client.post(f"/api/matches/{match.id}/lineup", json=lineup_payload_1, headers=admin_headers)
    assert res_l1.status_code == 200

    # 2. Submit Lineup for Team 2 -> Transitions match to LINEUP_SUBMITTED
    p2_ids = [p.id for p in db_session.query(Player).filter_by(team_id=t2.id).all()]
    lineup_payload_2 = {
        "team_id": t2.id,
        "players": [{"player_id": pid, "is_captain": (idx == 0), "is_wicket_keeper": (idx == 1)} for idx, pid in enumerate(p2_ids)]
    }
    res_l2 = client.post(f"/api/matches/{match.id}/lineup", json=lineup_payload_2, headers=admin_headers)
    assert res_l2.status_code == 200
    assert res_l2.json()["status"] == "LINEUP_SUBMITTED"

    # 3. Conduct Toss -> Transitions match to TOSS_DONE
    toss_res = client.post(f"/api/matches/{match.id}/toss", json={
        "toss_winner_id": t1.id,
        "toss_decision": "BAT"
    }, headers=admin_headers)
    assert toss_res.status_code == 200
    assert toss_res.json()["status"] == "TOSS_DONE"

    # 4. Start 1st Innings -> Transitions to INNINGS_1
    inn1_res = client.post(f"/api/matches/{match.id}/innings/start", headers=admin_headers)
    assert inn1_res.status_code == 200
    assert inn1_res.json()["status"] == "INNINGS_1"

# ==============================================================================
# STATE TRANSITION NEGATIVE TESTS (OUT-OF-ORDER ACTION REJECTIONS)
# ==============================================================================
def test_stt_negative_transitions(client, admin_headers, db_session):
    match, t1, t2 = setup_match(db_session)

    # Negative 1: Cannot conduct toss while still in SCHEDULED status
    res_toss = client.post(f"/api/matches/{match.id}/toss", json={
        "toss_winner_id": t1.id, "toss_decision": "BAT"
    }, headers=admin_headers)
    assert res_toss.status_code == 400
    assert "LINEUP_SUBMITTED" in res_toss.text

    # Negative 2: Cannot start innings while in SCHEDULED status
    res_start = client.post(f"/api/matches/{match.id}/innings/start", headers=admin_headers)
    assert res_start.status_code == 400

    # Negative 3: Cannot score delivery on SCHEDULED match
    res_score = client.post(f"/api/matches/{match.id}/score/delivery", json={
        "bowler_id": 1, "batsman_id": 2, "runs_off_bat": 1
    }, headers=admin_headers)
    assert res_score.status_code == 400
