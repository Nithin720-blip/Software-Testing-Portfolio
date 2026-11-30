import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db

@pytest.fixture
def client(db_session, client_override):
    app.dependency_overrides[get_db] = client_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["format"] == "T20"

def test_disallow_public_admin_registration(client):
    """EP/Security Test: Disallow self-registration with ADMIN role."""
    payload = {
        "username": "hacker_admin",
        "email": "hacker@test.com",
        "password": "Password123!",
        "role": "ADMIN"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 422
    assert "ADMIN" in response.text

def test_valid_viewer_registration_and_login(client):
    payload = {
        "username": "cricket_fan_1",
        "email": "fan1@cricket.org",
        "password": "SecurePassword123!",
        "role": "VIEWER"
    }
    reg_res = client.post("/api/auth/register", json=payload)
    assert reg_res.status_code == 201
    assert reg_res.json()["role"] == "VIEWER"

    # Login
    login_res = client.post("/api/auth/login", json={
        "username_or_email": "cricket_fan_1",
        "password": "SecurePassword123!"
    })
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    assert token is not None

def test_player_age_bva_boundaries(client, db_session):
    """BVA Test: Player Age bounds [15, 50]. Test 14 (Invalid) vs 15 (Valid)."""
    # Create tournament & team with admin
    from app.seed_admin import seed_admin
    from app.config import settings
    seed_admin(db=db_session)


    admin_login = client.post("/api/auth/login", json={
        "username_or_email": settings.ADMIN_USERNAME,
        "password": settings.ADMIN_PASSWORD
    })
    admin_token = admin_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Create tournament
    t_res = client.post("/api/tournaments", json={
        "name": "IPL T20 2026",
        "start_date": "2026-04-01",
        "end_date": "2026-05-30"
    }, headers=headers)
    assert t_res.status_code == 201
    t_id = t_res.json()["id"]

    # Create team
    team_res = client.post("/api/teams", json={
        "tournament_id": t_id,
        "name": "Chennai Super Kings",
        "short_code": "CSK",
        "home_ground": "M. A. Chidambaram Stadium"
    }, headers=headers)
    assert team_res.status_code == 201
    team_id = team_res.json()["id"]

    # BVA: Age 14 (Min - 1) -> Must fail
    res_age_14 = client.post(f"/api/teams/{team_id}/players", json={
        "name": "Underage Kid",
        "age": 14,
        "role": "BATSMAN",
        "batting_style": "RIGHT_HAND",
        "jersey_number": 10
    }, headers=headers)
    assert res_age_14.status_code == 422

    # BVA: Age 15 (Min boundary) -> Must pass
    res_age_15 = client.post(f"/api/teams/{team_id}/players", json={
        "name": "Young Prodigy",
        "age": 15,
        "role": "BATSMAN",
        "batting_style": "RIGHT_HAND",
        "jersey_number": 10
    }, headers=headers)
    assert res_age_15.status_code == 201
    assert res_age_15.json()["age"] == 15
