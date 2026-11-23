# Defect Report Template & Defect Tracking Log
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: IEEE 829 Incident Report Format  

---

## Defect Tracking Log Summary Table

*(Note: In accordance with academic honesty and zero-fabrication standards, entries below are populated during actual testing execution).*

| Defect ID | Summary / Title | Module | Severity | Priority | Status | Assigned To | Resolution |
|---|---|---|:---:|:---:|:---:|---|---|
| *BUG-001* | *[Logged upon execution discovery]* | - | - | - | OPEN | Backend Dev | - |

---

## Individual Defect Report Structure

### Defect ID: BUG-XXX
- **Summary**: Concise title describing the observed failure.
- **Module / Endpoint**: e.g., `/api/matches/{id}/score/delivery`
- **Environment**: Python 3.12, FastAPI, SQLite / MySQL 8.0
- **Severity**: Critical / High / Medium / Low
- **Priority**: P1 / P2 / P3 / P4
- **Reported By**: Software Testing Candidate
- **Status**: New $\to$ Assigned $\to$ In Progress $\to$ Fixed $\to$ Verified $\to$ Closed

### Pre-conditions:
1. Match is in state `INNINGS_1`.
2. Bowler A has delivered ball 6 of over 1.

### Steps to Reproduce:
1. Send `POST` to `/api/matches/1/score/delivery` with `bowler_id = Bowler A`.
2. Attempt to start over 2 with `bowler_id = Bowler A`.

### Expected Result:
HTTP `400 Bad Request` with message: `"Bowler cannot bowl consecutive overs"`.

### Actual Result:
*[Documented upon actual execution]*

### Screenshots / Logs / Payloads:
*[Attached authentic API responses]*

### Root Cause Analysis & Remediation:
*[Detailed code fix and verification test]*
