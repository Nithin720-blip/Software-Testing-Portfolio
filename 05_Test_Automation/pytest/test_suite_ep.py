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
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

# ==============================================================================
# EP TEST SUITE 1: USER REGISTRATION ROLE PARTITIONS
# ==============================================================================
@pytest.mark.parametrize("role,expected_status", [
    ("VIEWER", 201),      # Valid Partition P1
    ("SCORER", 201),      # Valid Partition P2
    ("ADMIN", 422),       # Invalid Partition P3 (Privilege Escalation attempt)
    ("SUPERUSER", 422),   # Invalid Partition P4 (Unknown Enum)
])
def test_ep_user_registration_roles(client, role, expected_status):
    payload = {
        "username": f"user_ep_{role.lower()}",
        "email": f"user_{role.lower()}@crickettournament.org",
        "password": "Password123!",
        "role": role
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == expected_status

# ==============================================================================
# EP TEST SUITE 2: TEAM SHORT CODE PARTITIONS
# ==============================================================================
@pytest.mark.parametrize("short_code,expected_status", [
    ("CSK", 201),   # Valid Partition P1: Exactly 3 uppercase letters
    ("MI", 422),    # Invalid Partition P2: Length < 3
    ("CSKK", 422),  # Invalid Partition P3: Length > 3
    ("csk", 422),   # Invalid Partition P4: Lowercase letters
    ("C12", 422),   # Invalid Partition P5: Alphanumeric with digits
    ("C#K", 422),   # Invalid Partition P6: Special characters
])
def test_ep_team_short_code_partitions(client, admin_headers, short_code, expected_status):
    # Setup tournament
    t_res = client.post("/api/tournaments", json={
        "name": f"Tourney {short_code}", "start_date": "2026-05-01", "end_date": "2026-05-30"
    }, headers=admin_headers)
    t_id = t_res.json()["id"]

    team_payload = {
        "tournament_id": t_id,
        "name": f"Team {short_code} Name",
        "short_code": short_code,
        "home_ground": "Stadium"
    }
    response = client.post("/api/teams", json=team_payload, headers=admin_headers)
    assert response.status_code == expected_status

# ==============================================================================
# EP TEST SUITE 3: PLAYER AGE DOMAIN PARTITIONS
# ==============================================================================
@pytest.mark.parametrize("age,expected_status", [
    (10, 422),  # Invalid Partition P1: Underage (< 15)
    (24, 201),  # Valid Partition P2: Eligible (15 <= Age <= 50)
    (58, 422),  # Invalid Partition P3: Overage (> 50)
])
def test_ep_player_age_partitions(client, admin_headers, age, expected_status):
    # Create tournament & team
    t_id = client.post("/api/tournaments", json={
        "name": f"Tourney Age {age}", "start_date": "2026-05-01", "end_date": "2026-05-30"
    }, headers=admin_headers).json()["id"]
    team_id = client.post("/api/teams", json={
        "tournament_id": t_id, "name": f"Team Age {age}", "short_code": "TMA", "home_ground": "Ground"
    }, headers=admin_headers).json()["id"]

    player_payload = {
        "name": f"Player {age}",
        "age": age,
        "role": "ALL_ROUNDER",
        "batting_style": "RIGHT_HAND",
        "jersey_number": 15
    }
    response = client.post(f"/api/teams/{team_id}/players", json=player_payload, headers=admin_headers)
    assert response.status_code == expected_status
