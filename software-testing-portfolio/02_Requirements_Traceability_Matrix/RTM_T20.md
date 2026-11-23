# Requirements Traceability Matrix (RTM) — T20 Cricket System
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: IEEE 829 Software Testing Deliverable  

| Req ID | Business Requirement Description | Testing Method | Test Case ID | Test Level | Automated Test Function |
|---|---|---|---|---|---|
| **REQ-AUTH-01** | Prevent public registration as `ADMIN` | EP / Security | `TC-AUTH-01` | API Integration | `test_disallow_public_admin_registration` |
| **REQ-AUTH-02** | Seed initial admin securely via CLI script | Functional | `TC-AUTH-02` | Unit / CLI | `test_cli_admin_seed` |
| **REQ-AUTH-03** | RBAC: Scorer cannot schedule matches | Security / RBAC | `TC-AUTH-03` | API Integration | `test_scorer_rbac_restrictions` |
| **REQ-TEAM-01** | Team creation with 3-char unique Short Code | EP / BVA | `TC-TEAM-01` | API Integration | `test_team_short_code_validations` |
| **REQ-TEAM-02a**| Gradual squad building ($0 \le N \le 18$) | EP / BVA | `TC-SQD-01` | API Integration | `test_gradual_squad_registration` |
| **REQ-TEAM-02b**| Squad maximum hard cap at 18 players | BVA | `TC-BVA-SQD-01`| API Integration | `test_squad_cap_at_18` |
| **REQ-PLAYER-01**| Player Age validation ($15 \le \text{Age} \le 50$) | BVA | `TC-BVA-AGE-01`| API Integration | `test_player_age_boundary_values` |
| **REQ-PLAYER-02**| Jersey number unique per team ($1 \le J \le 99$)| BVA / Unique | `TC-BVA-JRS-01`| API Integration | `test_player_jersey_uniqueness_bounds` |
| **REQ-MATCH-01** | Team A cannot play against itself ($A \ne B$) | Functional | `TC-MATCH-01` | API Integration | `test_distinct_teams_constraint` |
| **REQ-MATCH-02a**| Squad must have $\ge 11$ players for lineup | BVA | `TC-BVA-SQD-02`| API Integration | `test_squad_minimum_lineup_gate` |
| **REQ-MATCH-02b**| Playing XI requires exactly 11 players | EP / BVA | `TC-LIN-01` | API Integration | `test_playing_xi_exact_11_players` |
| **REQ-MATCH-02c**| Playing XI must designate Captain & Wicket-Keeper| Decision Table | `TC-DT-LIN-01` | API Integration | `test_playing_xi_captain_and_keeper_rules` |
| **REQ-SCORE-01** | Integer legal ball counting & over conversion | Unit Test | `TC-BAL-01` | Unit Test | `test_integer_ball_to_overs_conversion` |
| **REQ-SCORE-02** | Bowler 4-over maximum quota (24 legal balls) | BVA | `TC-BVA-BWL-01`| API Integration | `test_bowler_max_24_balls_quota` |
| **REQ-SCORE-03** | Prevent consecutive overs by same bowler | Decision Table | `TC-DT-BWL-01` | API Integration | `test_prevent_consecutive_overs_same_bowler` |
| **REQ-SCORE-04** | Wide / No-ball extras do not increment balls | Rules Engine | `TC-EXT-01` | API Integration | `test_extras_ball_count_rules` |
| **REQ-SCORE-05** | 10 wickets automatically ends innings | State Machine | `TC-STT-01` | API Integration | `test_all_out_ends_innings` |
| **REQ-SCORE-06** | Innings ends at 120 legal deliveries (20 overs) | BVA / State | `TC-BVA-INN-01`| API Integration | `test_innings_max_120_balls_reached` |
| **REQ-SCORE-07** | Chasing target reached terminates match immediately | Decision Table | `TC-DT-RES-01` | API Integration | `test_target_chased_match_win` |
| **REQ-PTS-01**  | Dynamic Standings calculation & T20 NRR | Calculation | `TC-PTS-01` | API Integration | `test_dynamic_points_and_nrr_calculation` |
