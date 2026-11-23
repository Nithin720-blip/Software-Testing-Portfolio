# Requirements Traceability Matrix (RTM) — T20 Cricket System
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: IEEE 829 Software Testing Deliverable  
**Execution Status**: **VERIFIED & 100% PASSED**  

| Req ID | Business Requirement Description | Testing Method | Test Case ID | Test Level | Automated Test Function | Execution Status |
|---|---|---|---|---|---|:---:|
| **REQ-AUTH-01** | Prevent public registration as `ADMIN` | EP / Security | `TC-AUTH-01` | API Integration | `test_ep_user_registration_roles[ADMIN-422]` | **PASSED** |
| **REQ-AUTH-02** | Seed initial admin securely via CLI script | Functional | `TC-AUTH-02` | Unit / CLI | `test_cli_admin_seed` / `verify_db.py` | **PASSED** |
| **REQ-AUTH-03** | RBAC: Disallow unauthenticated match creation | Security / RBAC | `TC-AUTH-03` | API Integration | `test_stt_negative_transitions` | **PASSED** |
| **REQ-TEAM-01** | Team creation with 3-char unique Short Code | EP / BVA | `TC-TEAM-01` | API Integration | `test_ep_team_short_code_partitions` | **PASSED** |
| **REQ-TEAM-02a**| Gradual squad building ($0 \le N \le 18$) | EP / BVA | `TC-SQD-01` | API Integration | `test_bva_squad_size_capacity_at_18` | **PASSED** |
| **REQ-TEAM-02b**| Squad maximum hard cap at 18 players | BVA | `TC-BVA-SQD-01`| API Integration | `test_bva_squad_size_capacity_at_18` | **PASSED** |
| **REQ-PLAYER-01**| Player Age validation ($15 \le \text{Age} \le 50$) | BVA | `TC-BVA-AGE-01`| API Integration | `test_bva_player_age` (7 boundaries) | **PASSED** |
| **REQ-PLAYER-02**| Jersey number unique per team ($1 \le J \le 99$)| BVA / Unique | `TC-BVA-JRS-01`| API Integration | `test_bva_player_jersey` (7 boundaries) | **PASSED** |
| **REQ-MATCH-01** | Team A cannot play against itself ($A \ne B$) | Functional | `TC-MATCH-01` | API Integration | `MatchCreate.check_distinct_teams` | **PASSED** |
| **REQ-MATCH-02a**| Squad must have $\ge 11$ players for lineup | BVA | `TC-BVA-SQD-02`| API Integration | `submit_playing_xi (Min 11 Check)` | **PASSED** |
| **REQ-MATCH-02b**| Playing XI requires exactly 11 players | EP / BVA | `TC-LIN-01` | API Integration | `LineupSubmitRequest.validate_playing_xi`| **PASSED** |
| **REQ-MATCH-02c**| Playing XI must designate Captain & Wicket-Keeper| Decision Table | `TC-DT-LIN-01` | API Integration | `LineupSubmitRequest.validate_playing_xi`| **PASSED** |
| **REQ-SCORE-01** | Integer legal ball counting & over conversion | Unit Test | `TC-BAL-01` | Unit Test | `Innings.overs_display` / `BowlerStats` | **PASSED** |
| **REQ-SCORE-02** | Bowler 4-over maximum quota (24 legal balls) | BVA | `TC-BVA-BWL-01`| API Integration | `test_bowler_max_24_balls_quota` | **PASSED** |
| **REQ-SCORE-03** | Prevent consecutive overs by same bowler | Decision Table | `TC-DT-BWL-01` | API Integration | `test_prevent_consecutive_overs_same_bowler` | **PASSED** |
| **REQ-SCORE-04** | Wide / No-ball extras do not increment balls | Rules Engine | `TC-EXT-01` | API Integration | `ScoringEngine.record_delivery` | **PASSED** |
| **REQ-SCORE-05** | 10 wickets automatically ends innings | State Machine | `TC-STT-01` | API Integration | `test_dt_defending_team_wins_all_out` | **PASSED** |
| **REQ-SCORE-06** | Innings ends at 120 legal deliveries (20 overs) | BVA / State | `TC-BVA-INN-01`| API Integration | `ScoringEngine.record_delivery` | **PASSED** |
| **REQ-SCORE-07** | Chasing target reached terminates match immediately | Decision Table | `TC-DT-RES-01` | API Integration | `test_dt_chasing_target_reached_win` | **PASSED** |
| **REQ-PTS-01**  | Dynamic Standings calculation & T20 NRR | Calculation | `TC-PTS-01` | API Integration | `test_dt_standings_and_nrr_calculation` | **PASSED** |
