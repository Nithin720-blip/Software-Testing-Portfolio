import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from app.config import settings
from app.seed_admin import seed_admin

@pytest.fixture
def client(db_session, client_override):
    app.dependency_overrides[get_db] = client_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def admin_headers(client, db_session):
    seed_admin(db=db_session)
    login_res = client.post("/api/auth/login", json={
        "username_or_email": settings.ADMIN_USERNAME,
        "password": settings.ADMIN_PASSWORD
    })
    return {"Authorization": f"Bearer {login_res.json()['access_token']}"}

# ==============================================================================
# BVA TEST SUITE 1: PLAYER AGE BOUNDARY VALUE ANALYSIS ([15, 50])
# ==============================================================================
@pytest.mark.parametrize("age,classification,expected_status", [
    (14, "Min - 1 (Invalid)", 422),
    (15, "Min Boundary (Valid)", 201),
    (16, "Min + 1 (Valid)", 201),
    (32, "Nominal (Valid)", 201),
    (49, "Max - 1 (Valid)", 201),
    (50, "Max Boundary (Valid)", 201),
    (51, "Max + 1 (Invalid)", 422),
])
def test_bva_player_age(client, admin_headers, age, classification, expected_status):
    t_id = client.post("/api/tournaments", json={
        "name": f"Tourney BVA Age {age}", "start_date": "2026-05-01", "end_date": "2026-05-30"
    }, headers=admin_headers).json()["id"]
    team_id = client.post("/api/teams", json={
        "tournament_id": t_id, "name": f"Team Age {age}", "short_code": "AGE", "home_ground": "Ground"
    }, headers=admin_headers).json()["id"]

    response = client.post(f"/api/teams/{team_id}/players", json={
        "name": f"Player Age {age}",
        "age": age,
        "role": "BATSMAN",
        "batting_style": "RIGHT_HAND",
        "jersey_number": 10
    }, headers=admin_headers)
    assert response.status_code == expected_status

# ==============================================================================
# BVA TEST SUITE 2: JERSEY NUMBER BOUNDARY VALUE ANALYSIS ([1, 99])
# ==============================================================================
@pytest.mark.parametrize("jersey,classification,expected_status", [
    (0, "Min - 1 (Invalid)", 422),
    (1, "Min Boundary (Valid)", 201),
    (2, "Min + 1 (Valid)", 201),
    (50, "Nominal (Valid)", 201),
    (98, "Max - 1 (Valid)", 201),
    (99, "Max Boundary (Valid)", 201),
    (100, "Max + 1 (Invalid)", 422),
])
def test_bva_player_jersey(client, admin_headers, jersey, classification, expected_status):
    t_id = client.post("/api/tournaments", json={
        "name": f"Tourney Jrs {jersey}", "start_date": "2026-05-01", "end_date": "2026-05-30"
    }, headers=admin_headers).json()["id"]
    team_id = client.post("/api/teams", json={
        "tournament_id": t_id, "name": f"Team Jrs {jersey}", "short_code": "JRS", "home_ground": "Ground"
    }, headers=admin_headers).json()["id"]

    response = client.post(f"/api/teams/{team_id}/players", json={
        "name": f"Player Jersey {jersey}",
        "age": 25,
        "role": "BOWLER",
        "batting_style": "RIGHT_HAND",
        "jersey_number": jersey
    }, headers=admin_headers)
    assert response.status_code == expected_status

# ==============================================================================
# BVA TEST SUITE 3: SQUAD SIZE CAPACITY HARD CAP AT 18
# ==============================================================================
def test_bva_squad_size_capacity_at_18(client, admin_headers):
    t_id = client.post("/api/tournaments", json={
        "name": "Tourney Squad Cap", "start_date": "2026-05-01", "end_date": "2026-05-30"
    }, headers=admin_headers).json()["id"]
    team_id = client.post("/api/teams", json={
        "tournament_id": t_id, "name": "Cap Team", "short_code": "CAP", "home_ground": "Ground"
    }, headers=admin_headers).json()["id"]

    # Register 18 players gradually (0 -> 18)
    for i in range(1, 19):
        res = client.post(f"/api/teams/{team_id}/players", json={
            "name": f"Squad Player {i}",
            "age": 22,
            "role": "BATSMAN",
            "jersey_number": i
        }, headers=admin_headers)
        assert res.status_code == 201

    # Attempting to register the 19th player must fail (Max + 1)
    res_19 = client.post(f"/api/teams/{team_id}/players", json={
        "name": "Player 19",
        "age": 22,
        "role": "BATSMAN",
        "jersey_number": 19
    }, headers=admin_headers)
    assert res_19.status_code == 400
    assert "Squad capacity reached" in res_19.text
