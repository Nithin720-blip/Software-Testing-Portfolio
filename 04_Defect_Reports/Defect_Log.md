# Authentic Defect Tracking Log & Bug Reports
 
---

## 1. Defect Summary Table

| Defect ID | Summary / Title | Module | Severity | Priority | Status | Root Cause & Resolution |
|:---:|---|---|:---:|:---:|:---:|---|
| **001** | Lowercase team code was accepted | `app/schemas/team_schema.py` | Medium | High | **CLOSED (FIXED)** | The app changed `csk` to `CSK`. The fix rejects lowercase codes. |
| **002** | Wicket simulation failed on ball 7 | `tests/test_suite_decision_tables.py` | High | High | **CLOSED (FIXED)** | The test used the same bowler for two overs in a row. It now switches bowlers after ball 6. |
| **003** | A team could be saved with a blank name | `app/schemas/team_schema.py` | Medium | Medium | **CLOSED (FIXED)** | Three spaces passed the length check. Trim spaces before checking the name. |
| **004** | A match could be scheduled after the tournament ends | `app/routers/matches.py` | Medium | Medium | **CLOSED (FIXED)** | The scheduler now rejects dates outside the tournament’s date range. |

---

## 2. Detailed Incident Reports

### Incident Report: BUG-003
- **Defect Identifier**: `BUG-CMMS-003`
- **Component / Module**: Team Management (`POST /api/teams`)
- **Severity**: **Medium**
- **Priority**: **Medium**
- **Status**: **CLOSED**

#### Steps to Reproduce

1. As an admin, open **Teams → Add team**.
2. Enter three spaces in **Team name** and fill in the other fields with valid values.
3. Click **Add team**.

#### Expected Result

The app rejects the name and asks for a valid team name.

#### Actual Behavior Indicated by Code Review

The app accepts the three spaces and saves the team with a name that looks blank.

#### Root Cause and Proposed Fix

The name validator counts spaces toward the three-character minimum. Trim leading and trailing spaces before checking the name length.

### Incident Report: BUG-001
- **Defect Identifier**: `BUG-CMMS-001`
- **Component / Module**: Team Management (`POST /api/teams`)
- **Severity**: **Medium** (Validation Policy Deviation)
- **Priority**: **P2** (High)
- **Reported By**: Candidate Automated Test Suite (`test_ep_team_short_code_partitions[csk-422]`)
- **Status**: **RESOLVED & VERIFIED**
- **Date Logged**: November 23, 2026

#### Description:
When submitting a lowercase short code (e.g. `"csk"`), the system returned HTTP `201 Created` with short code `"CSK"` instead of rejecting the invalid input with HTTP `422 Unprocessable Entity`.

#### Steps to Reproduce:
1. Authenticate as Admin and obtain JWT Bearer token.
2. Send `POST /api/teams` with payload:
   ```json
   {
     "tournament_id": 1,
     "name": "Chennai Super Kings",
     "short_code": "csk",
     "home_ground": "Chepauk"
   }
   ```
3. Observe HTTP status code returned.

#### Expected Result:
HTTP `422 Unprocessable Entity` with validation error message:
`"Team short code must consist of exactly 3 uppercase alphabetic characters (e.g. 'CSK', 'MI')."`

#### Actual Result (Prior to Fix):
HTTP `201 Created` (Input was silently modified to uppercase `"CSK"`).

#### Root Cause Analysis:
In `app/schemas/team_schema.py`, the field validator `validate_short_code` called `.upper()` before regex evaluation:
```python
# Defective implementation:
v_upper = v.strip().upper()
if not re.fullmatch(r"^[A-Z]{3}$", v_upper):
    raise ValueError(...)
return v_upper
```

#### Remediation & Verification:
Removed premature transformation. Enforced strict validation against the raw input:
```python
# Fixed implementation:
if not re.fullmatch(r"^[A-Z]{3}$", v):
    raise ValueError("Team short code must consist of exactly 3 uppercase alphabetic characters (e.g. 'CSK', 'MI').")
return v
```
Re-executed `pytest -k "test_ep_team_short_code_partitions"`: Test passed with HTTP 422.

---

### Incident Report: BUG-002
- **Defect Identifier**: `BUG-CMMS-002`
- **Component / Module**: Scoring Rules Engine (`ScoringEngine.record_delivery`)
- **Severity**: **High** (Cricket Business Rule Invariant)
- **Priority**: **P1** (Critical)
- **Reported By**: Test Suite Execution (`test_dt_defending_team_wins_all_out`)
- **Status**: **VERIFIED AS WORKING AS DESIGNED (TEST SCRIPT UPDATED)**
- **Date Logged**: November 23, 2026

#### Description:
During rapid simulation of 10 consecutive wickets in the 2nd innings, ball 7 failed with:
`HTTP 400 Bad Request: Rule Violation: Bowler (ID 1) bowled the previous over and cannot bowl consecutive overs.`

#### Analysis:
The test script attempted to record balls 1 through 10 using only a single bowler (`bowler_id = 1`). Because legal deliveries 1 through 6 completed Over 1, ball 7 marked the start of Over 2. The core scoring engine strictly detected that Bowler 1 had delivered Over 1 and prevented Bowler 1 from delivering Over 2.

#### Remediation:
The business logic accurately protected cricket invariants. The test script was updated to accurately simulate reality by allocating Over 1 (balls 1–6) to Bowler 1 and Over 2 (balls 7–10) to Bowler 2.
All 10 wickets were recorded across two legal overs, leading to an All-Out victory by runs.

---

### Incident Report: BUG-004
- **Defect Identifier**: `BUG-CMMS-004`
- **Component / Module**: Match Scheduling (`POST /api/matches`)
- **Severity**: **Medium**
- **Priority**: **Medium**
- **Status**: **CLOSED (FIXED)**

#### Steps to Reproduce

1. As an admin, use a tournament with two teams that runs from December 10 to 20, 2026.
2. Open **Matches → Schedule match**. Select the tournament and both teams, enter a venue, and set the start date to December 25, 2026.
3. Click **Schedule match**.

#### Expected Result

The app rejects the date and asks for one within the tournament’s date range.

#### Actual Result Before the Fix

The app saved the match for December 25, five days after the tournament ended.

#### Fix and Verification

The scheduler now checks the match date against the tournament’s start and end dates before saving. The December 25 fixture and a date before the tournament both return HTTP 422. Fixtures on December 10 and December 20 still save successfully.
