# IEEE 829 Complete Test Plan & Strategy
**Document Identifier**: TP-CMMS-T20-FINAL  
**Project**: Cricket Match Management System (T20 Format)  
**Evaluation Scope**: Software Testing Laboratory Evaluation (20 Marks)  
**Standard**: IEEE 829 Standard for Software and System Test Documentation  

---

## 1. Test Plan Identifier & Approvals
- **Identifier**: `TP-CMMS-T20-FINAL-V1.0`
- **Lead QA Engineer**: Software Testing Candidate
- **Academic Evaluator**: Software Testing Laboratory Assessor
- **Evaluation Weight**: 20 Marks

---

## 2. Introduction & Purpose
This document provides the definitive Master Test Plan for the **Cricket Match Management System (T20 Format)**. The application is built using Python (FastAPI), MySQL/SQLAlchemy, and Pytest. The primary objective is to demonstrate four core Black-Box testing techniques:
1. **Equivalence Partitioning (EP)**
2. **Boundary Value Analysis (BVA)**
3. **Decision Table Testing (DTT)**
4. **State Transition Testing (STT)**

Additionally, it showcases automated API integration testing (via Pytest and Postman/Newman), authentic defect tracking, test environment isolation, and dynamic standings calculation with official T20 Net Run Rate (NRR) computation.

---

## 3. Items Under Test & Scope

### 3.1 Modules Under Test
- **Module 1: Authentication & Access Control**
  - Registration role guards (`VIEWER` and `SCORER` permitted; `ADMIN` strictly prohibited).
  - Secure CLI admin provisioning (`python -m app.seed_admin`).
  - JWT token validation and RBAC route dependencies.
- **Module 2: Team Management**
  - Gradual squad building ($0 \le \text{count} \le 18$).
  - 3-character uppercase unique short code validation (`^[A-Z]{3}$`).
- **Module 3: Player Management**
  - Player age bounds ($15 \le \text{Age} \le 50$).
  - Jersey number uniqueness within team ($1 \le \text{Jersey} \le 99$).
- **Module 4: Match Management & Lineup Selection**
  - Scheduling between two distinct teams ($A \ne B$).
  - Minimum squad threshold for match selection ($\ge 11$ players).
  - Playing XI nomination rules: exactly 11 players, exactly 1 Captain, $\ge 1$ Wicket-Keeper.
  - Toss recording and decision.
- **Module 5: Scorecard & Bowling Rules Engine**
  - Integer legal ball counting ($0 \dots 120$ balls per innings).
  - Bowler 4-over maximum quota (24 legal balls).
  - Prevention of consecutive overs by the same bowler.
  - Extras bookkeeping (Wides/No-Balls add runs without incrementing legal balls; Byes/Leg-byes increment balls).
  - Second innings target chasing and tie resolution.
- **Module 6: Dynamic Tournament Standings**
  - Dynamic points table calculation from completed match records.
  - Official T20 Net Run Rate (NRR) computation with 120-ball all-out normalization.

### 3.2 Features Excluded from Scope
- Formats other than T20 (ODIs, Test matches, and custom over matches are permanently excluded).
- Ticketing and payment gateway processing.

---

## 4. Test Strategy & Architectural Isolation

### 4.1 Test Database Isolation (Zero Contamination)
- **Problem Statement**: Running automated test suites against a development or production database causes state contamination, dirty reads, and flaky assertions.
- **Remediation**:
  - Development Database: `DATABASE_URL=mysql+pymysql://.../cricket_dev_db` (with SQLite file fallback).
  - Test Database: `TEST_DATABASE_URL=sqlite:///:memory:`.
  - In `conftest.py`, Pytest initializes the schema on an in-memory SQLite engine using `StaticPool`.
  - Every individual test function runs inside an isolated transaction that is rolled back upon test completion (`session.rollback()`).

### 4.2 Multi-Layer Verification Hierarchy
1. **Unit / Rules Layer**: Pure functions, over conversions ($119 \text{ balls} = \text{"19.5"}$), and NRR formulas.
2. **API Integration Layer**: FastAPI `TestClient` executing HTTP endpoints against isolated test database sessions.
3. **CLI / End-to-End Layer**: Postman collection executed via the Newman CLI runner against the live HTTP service.

---

## 5. Pass/Fail Criteria
- **Test Suite Pass**: $100\%$ of all automated Pytest scenarios and Newman assertion tests must pass without uncaught exceptions.
- **Code Coverage Target**: $\ge 80\%$ line coverage across all application modules. (Actual achieved: **84%**).
- **Security Invariant**: Any public attempt to register an `ADMIN` account must be rejected with HTTP `422`.

---

## 6. Suspension and Resumption Criteria
- **Suspension**: Failure of database driver or corruption of isolated test fixtures.
- **Resumption**: Re-initialization of memory database pool and fixture teardown.

---

## 7. Test Deliverables Portfolio Summary
1. `01_Test_Plan/IEEE_829_Test_Plan.md` (This document)
2. `02_Requirements_Traceability_Matrix/RTM_T20.md` (100% Traced)
3. `03_Black_Box_Test_Specifications/` (EP, BVA, Decision Tables, State Transitions)
4. `04_Automated_Test_Scripts/` (Pytest test suites & Postman collection)
5. `05_Test_Execution_Reports/` (Pytest terminal log & HTML coverage report)
6. `06_Defect_Reports/Defect_Log.md` (Authentic bug tracking log)
7. `07_Screenshots/Execution_Logs_and_Evidence.md` (Newman run & test pass evidence)
8. `08_Final_Testing_Summary/Final_Testing_Summary_Report.md` (Executive summary & Viva defense)
