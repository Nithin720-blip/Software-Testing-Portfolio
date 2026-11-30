# IEEE 829 Test Plan Template (T20 Cricket Match Management System)
**Document Identifier**: TP-CMMS-T20-001  
**Project**: Cricket Match Management System (T20 Format)  
**Evaluation**: Software Testing Laboratory Assignment (20 Marks)  
**Author**: Candidate Testing Team  
**Date**: November 2026  

---

## 1. Introduction & Objectives
This Test Plan defines the scope, strategy, testing methodologies, resources, schedules, and deliverables for validating the T20 Cricket Match Management System (CMMS). The primary testing focus is rigorous demonstration of:
- Equivalence Partitioning (EP)
- Boundary Value Analysis (BVA)
- Decision Table Testing (DTT)
- State Transition Testing (STT)
- Automated API Integration Testing (Pytest + Postman)

## 2. Test Items (Modules under Test)
1. **Module 1**: Authentication & Role-Based Access Control (RBAC)
2. **Module 2**: Team Management & Gradual Squad Building ($0 \le N \le 18$)
3. **Module 3**: Player Profile & Constraint Validation ($15 \le \text{Age} \le 50$, Unique Jersey $1 \le J \le 99$)
4. **Module 4**: Match Scheduling & Playing XI Nomination (11 Players, Captain, Wicket-Keeper)
5. **Module 5**: Scorecard & Bowling Rules Engine (Integer Ball Counting, Bowler Max 24 balls, Non-consecutive overs)
6. **Module 6**: Dynamic Tournament Standings & Net Run Rate (NRR) Calculation

## 3. Features to be Tested
- Integer ball counters ($0 \dots 120$ balls) and over conversion format.
- Bowler over quota ($4 \text{ overs} = 24 \text{ legal deliveries}$) and consecutive over rejection.
- Playing XI lineup validation gates.
- Finite State Machine transitions (`SCHEDULED` $\to$ `LINEUP_SUBMITTED` $\to$ `TOSS_DONE` $\to$ `INNINGS_1` $\to$ `INNINGS_BREAK` $\to$ `INNINGS_2` $\to$ `COMPLETED`).
- Second innings target chasing decision rules.
- Dynamic NRR computation accuracy.

## 4. Features Not to be Tested
- Multi-format tournaments (ODI / Test matches are out of scope; system is T20 dedicated).
- Payment gateways and live ticket booking.

## 5. Item Pass/Fail Criteria
- **Pass**: All API endpoints return expected HTTP status codes, correct JSON bodies, and zero uncaught exceptions.
- **Fail**: Any deviation between expected status/data and actual response, or violation of cricket business invariants.

## 6. Suspension and Resumption Criteria
- **Suspension**: Inability to connect to database or failure of core authentication endpoints.
- **Resumption**: Re-establishment of isolated test database session and valid token generation.

## 7. Test Deliverables
- Requirements Traceability Matrix (RTM)
- Black-Box Test Design Specifications (EP, BVA, Decision Tables, State Transitions)
- Automated Pytest Suite & HTML Coverage Report ($>85\%$)
- Postman Collection with automated test scripts
- Defect Reports and Bug Life Cycle Logs
- Final Testing Summary Report
