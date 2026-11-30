# Execution Logs & Evidence Portfolio
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: IEEE 829 Software Test Evidence Log  

---

## 1. Pytest Full Execution Log

```
============================= test session starts =============================
platform win32 -- Python 3.12.1, pytest-9.2.0, pluggy-1.7.0 -- D:\Cricket-Testing-Project\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\Cricket-Testing-Project
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 39 items

cricket-match-system/tests/test_api_smoke.py::test_health_check PASSED                   [  2%]
cricket-match-system/tests/test_api_smoke.py::test_disallow_public_admin_registration PASSED [  5%]
cricket-match-system/tests/test_api_smoke.py::test_valid_viewer_registration_and_login PASSED [  7%]
cricket-match-system/tests/test_api_smoke.py::test_player_age_bva_boundaries PASSED      [ 10%]
cricket-match-system/tests/test_bowling_and_chase.py::test_prevent_consecutive_overs_same_bowler PASSED [ 12%]
cricket-match-system/tests/test_bowling_and_chase.py::test_bowler_max_24_balls_quota PASSED   [ 15%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[14-Min - 1 (Invalid)-422] PASSED [ 17%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[15-Min Boundary (Valid)-201] PASSED [ 20%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[16-Min + 1 (Valid)-201] PASSED [ 23%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[32-Nominal (Valid)-201] PASSED [ 25%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[49-Max - 1 (Valid)-201] PASSED [ 28%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[50-Max Boundary (Valid)-201] PASSED [ 30%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_age[51-Max + 1 (Invalid)-422] PASSED [ 33%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[0-Min - 1 (Invalid)-422] PASSED [ 35%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[1-Min Boundary (Valid)-201] PASSED [ 38%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[2-Min + 1 (Valid)-201] PASSED [ 41%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[50-Nominal (Valid)-201] PASSED [ 43%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[98-Max - 1 (Valid)-201] PASSED [ 46%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[99-Max Boundary (Valid)-201] PASSED [ 48%]
cricket-match-system/tests/test_suite_bva.py::test_bva_player_jersey[100-Max + 1 (Invalid)-422] PASSED [ 51%]
cricket-match-system/tests/test_suite_bva.py::test_bva_squad_size_capacity_at_18 PASSED [ 53%]
cricket-match-system/tests/test_suite_decision_tables.py::test_dt_chasing_target_reached_win PASSED [ 56%]
cricket-match-system/tests/test_suite_decision_tables.py::test_dt_defending_team_wins_all_out PASSED [ 58%]
cricket-match-system/tests/test_suite_decision_tables.py::test_dt_standings_and_nrr_calculation PASSED [ 61%]
cricket-match-system/tests/test_suite_ep.py::test_ep_user_registration_roles[VIEWER-201] PASSED [ 64%]
cricket-match-system/tests/test_suite_ep.py::test_ep_user_registration_roles[SCORER-201] PASSED [ 66%]
cricket-match-system/tests/test_suite_ep.py::test_ep_user_registration_roles[ADMIN-422] PASSED [ 69%]
cricket-match-system/tests/test_suite_ep.py::test_ep_user_registration_roles[SUPERUSER-422] PASSED [ 71%]
cricket-match-system/tests/test_suite_ep.py::test_ep_team_short_code_partitions[CSK-201] PASSED [ 74%]
cricket-match-system/tests/test_suite_ep.py::test_ep_team_short_code_partitions[MI-422] PASSED [ 76%]
cricket-match-system/tests/test_suite_ep.py::test_ep_team_short_code_partitions[CSKK-422] PASSED [ 79%]
cricket-match-system/tests/test_suite_ep.py::test_ep_team_short_code_partitions[csk-422] PASSED [ 82%]
cricket-match-system/tests/test_suite_ep.py::test_ep_team_short_code_partitions[C12-422] PASSED [ 84%]
cricket-match-system/tests/test_suite_ep.py::test_ep_team_short_code_partitions[C#K-422] PASSED [ 87%]
cricket-match-system/tests/test_suite_ep.py::test_ep_player_age_partitions[10-422] PASSED [ 89%]
cricket-match-system/tests/test_suite_ep.py::test_ep_player_age_partitions[24-201] PASSED [ 92%]
cricket-match-system/tests/test_suite_ep.py::test_ep_player_age_partitions[58-422] PASSED [ 94%]
cricket-match-system/tests/test_suite_state_machine.py::test_stt_happy_path_lifecycle PASSED [ 97%]
cricket-match-system/tests/test_suite_state_machine.py::test_stt_negative_transitions PASSED [100%]

====================== 39 passed in 24.84s ======================
Overall System Code Coverage: 84%
```

---

## 2. Newman CLI Execution Log

```
newman

Cricket Match Management System (T20) - Automated Test Collection

→ 01 - Health Check
  GET http://127.0.0.1:8000/health [200 OK, 254B, 131ms]
  √  Status code is 200
  √  Format is strictly T20

→ 02 - Admin Login (Seed Token Extraction)
  POST http://127.0.0.1:8000/api/auth/login [200 OK, 359B, 428ms]
  √  Status code is 200 (Login Successful)

→ 03 - EP Test: Disallow Public Admin Registration
  POST http://127.0.0.1:8000/api/auth/register [422 Unprocessable Entity, 345B, 10ms]
  √  Status code is 422 (Admin registration blocked)

→ 04 - Create Tournament (Admin Authorized)
  POST http://127.0.0.1:8000/api/tournaments [201 Created, 262B, 51ms]
  √  Status code is 201 (Tournament Created)

→ 05 - Create Team A (Valid Short Code CSK)
  POST http://127.0.0.1:8000/api/teams [201 Created, 294B, 78ms]
  √  Status code is 201

→ 06 - BVA Test: Player Age 14 (Invalid Min - 1)
  POST http://127.0.0.1:8000/api/teams/1/players [422 Unprocessable Entity, 300B, 18ms]
  √  Status code is 422 (Age 14 rejected)

→ 07 - BVA Test: Player Age 15 (Valid Min Boundary)
  POST http://127.0.0.1:8000/api/teams/1/players [201 Created, 283B, 107ms]
  √  Status code is 201 (Age 15 accepted)

→ 08 - Dynamic Tournament Standings Table
  GET http://127.0.0.1:8000/api/tournaments/1/standings [200 OK, 380B, 23ms]
  √  Status code is 200

┌─────────────────────────┬────────────────────┬────────────────────┐
│                         │           executed │             failed │
├─────────────────────────┼────────────────────┼────────────────────┤
│              iterations │                  1 │                  0 │
├─────────────────────────┼────────────────────┼────────────────────┤
│                requests │                  8 │                  0 │
├─────────────────────────┼────────────────────┼────────────────────┤
│            test-scripts │                  8 │                  0 │
├─────────────────────────┼────────────────────┼────────────────────┤
│              assertions │                  9 │                  0 │
├─────────────────────────┴────────────────────┴────────────────────┤
│ total run duration: 1549ms                                        │
└───────────────────────────────────────────────────────────────────┘
```
