# Authentic Defect Tracking Log & Bug Reports
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: IEEE 829 Software Test Incident Report Format  
**Evaluation**: Software Testing Laboratory Assignment (20 Marks)  

---

## 1. Defect Summary Table

| Defect ID | Summary / Title | Module | Severity | Priority | Status | Root Cause & Resolution |
|:---:|---|---|:---:|:---:|:---:|---|
| **BUG-001** | Lowercase team short code silently auto-uppercased instead of returning HTTP 422 | `app/schemas/team_schema.py` | Medium | High | **CLOSED (FIXED)** | `v.strip().upper()` was mutating input rather than validating. Replaced with strict regex `re.fullmatch(r"^[A-Z]{3}$", v)`. |
| **BUG-002** | Rapid wicket simulation triggered consecutive over violation | `tests/test_suite_decision_tables.py` | High | High | **CLOSED (FIXED)** | Test loop used same bowler across over boundaries (balls 1–10). Scoring engine correctly caught the violation; test was updated to alternate bowlers after ball 6. |
| **BUG-003** | Starlette `TemplateResponse` positional argument ordering caused 500 on Web UI | `app/main.py` | High | High | **CLOSED (FIXED)** | Starlette 1.x expects `(request, name, context)`. Passing positional `("dashboard.html", context)` caused Jinja cache key to treat dict as template name (`TypeError: unhashable type: 'dict'`). Resolved using explicit keyword parameters. |

---

## 2. Detailed Incident Reports

### Incident Report: BUG-003
- **Defect Identifier**: `BUG-CMMS-003`
- **Component / Module**: Web UI Frontend (`/` and `/dashboard`)
- **Severity**: **High** (Web Interface Unreachable)
- **Priority**: **P1** (Critical)
- **Reported By**: User Web Server Execution
- **Status**: **RESOLVED & VERIFIED**
- **Date Logged**: November 23, 2026

#### Description:
Navigating to the root URL `/` or `/dashboard` on the live server triggered an HTTP 500 Internal Server Error with `TypeError: unhashable type: 'dict'`.

#### Root Cause Analysis:
In modern versions of Starlette (`1.10.0`), the method signature for `Jinja2Templates.TemplateResponse` is:
`def TemplateResponse(self, request: Request, name: str, context: dict = None, ...)`
The code previously invoked:
`templates.TemplateResponse("dashboard.html", {"request": request, ...})`
Because `"dashboard.html"` was passed in the first position (`request`), and the dictionary in the second position (`name`), Starlette attempted to query Jinja's template cache using the dictionary as the cache key (`self.cache[key]`), throwing `TypeError: unhashable type: 'dict'`.

#### Remediation & Verification:
Updated `dashboard_view` in `app/main.py` to use keyword arguments:
```python
return templates.TemplateResponse(
    request=request,
    name="dashboard.html",
    context={
        "app_name": settings.APP_NAME,
        "version": "1.0.0",
        "format": "T20 (20 Overs / 120 Legal Balls)"
    }
)
```
Verified with TestClient: Both `/` (redirect) and `/dashboard` now return HTTP `200 OK` (6,423 bytes HTML).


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
