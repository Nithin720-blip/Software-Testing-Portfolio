# State Transition Testing (STT) Specification
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: ISO/IEC/IEEE 29119 Software Testing Standards  
**Scope**: Verification of the Finite State Machine governing the T20 match lifecycle  

---

## 1. Formal Match State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED : Match Scheduled
    SCHEDULED --> LINEUP_SUBMITTED : Both Playing XIs Nominated (11 each)
    SCHEDULED --> ABANDONED : Weather / Forfeit

    LINEUP_SUBMITTED --> TOSS_DONE : Toss Recorded (Winner & Decision)
    LINEUP_SUBMITTED --> ABANDONED : Weather / Forfeit

    TOSS_DONE --> INNINGS_1 : 1st Innings Started
    TOSS_DONE --> ABANDONED : Weather / Forfeit

    INNINGS_1 --> INNINGS_BREAK : 120 Legal Balls OR 10 Wickets
    INNINGS_1 --> ABANDONED : Match Called Off

    INNINGS_BREAK --> INNINGS_2 : 2nd Innings Started
    INNINGS_BREAK --> ABANDONED : Match Called Off

    INNINGS_2 --> COMPLETED : Target Reached OR Target Defended
    INNINGS_2 --> TIED : Scores Level at 120 Balls or 10 Wickets
    INNINGS_2 --> ABANDONED : Match Called Off

    COMPLETED --> [*]
    TIED --> [*]
    ABANDONED --> [*]
```

---

## 2. State-Event Transition Matrix

| Current State ($S_i$) | Event: Submit Lineup | Event: Conduct Toss | Event: Start Innings | Event: Delivery Scored | Event: Innings End Condition | Event: Target Reached | Event: Call Abandon |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **`SCHEDULED`** | $\to$ `LINEUP_SUBMITTED` | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | $\to$ `ABANDONED` |
| **`LINEUP_SUBMITTED`** | Update Lineup | $\to$ `TOSS_DONE` | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | $\to$ `ABANDONED` |
| **`TOSS_DONE`** | Invalid (400) | Invalid (400) | $\to$ `INNINGS_1` | Invalid (400) | Invalid (400) | Invalid (400) | $\to$ `ABANDONED` |
| **`INNINGS_1`** | Invalid (400) | Invalid (400) | Invalid (400) | Increment Score | $\to$ `INNINGS_BREAK` | Invalid (400) | $\to$ `ABANDONED` |
| **`INNINGS_BREAK`**| Invalid (400) | Invalid (400) | $\to$ `INNINGS_2` | Invalid (400) | Invalid (400) | Invalid (400) | $\to$ `ABANDONED` |
| **`INNINGS_2`** | Invalid (400) | Invalid (400) | Invalid (400) | Increment Score | $\to$ `COMPLETED` / `TIED` | $\to$ `COMPLETED` | $\to$ `ABANDONED` |
| **`COMPLETED`** | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) |
| **`TIED`** | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) |
| **`ABANDONED`** | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) | Invalid (400) |

---

## 3. Negative State Transition Test Cases
Negative tests ensure that the system strictly prevents illegal out-of-order state jumps:

| Test Case ID | Initial State | Attempted Illegal Event | Expected HTTP Status | Expected Failure Assertion |
|---|---|---|:---:|---|
| **STT-NEG-01** | `SCHEDULED` | Conduct Toss (`POST /matches/{id}/toss`) | `400` | Lineups must be submitted before toss |
| **STT-NEG-02** | `SCHEDULED` | Start Innings (`POST /matches/{id}/innings/start`) | `400` | Toss must be conducted before innings |
| **STT-NEG-03** | `TOSS_DONE` | Score Delivery (`POST /matches/{id}/score/delivery`) | `400` | Innings 1 has not started |
| **STT-NEG-04** | `INNINGS_1` | Start Innings 2 (`POST /matches/{id}/innings/start`) | `400` | Innings 1 still in progress |
| **STT-NEG-05** | `COMPLETED` | Score Delivery (`POST /matches/{id}/score/delivery`) | `400` | Match already completed |
| **STT-NEG-06** | `ABANDONED` | Conduct Toss (`POST /matches/{id}/toss`) | `400` | Match abandoned |
