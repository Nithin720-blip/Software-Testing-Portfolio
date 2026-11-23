# Decision Table Testing (DTT) Specification
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: ISO/IEC/IEEE 29119 Software Testing Standards  
**Scope**: Combinatorial logic for bowler eligibility, match outcome decisions, and tournament points  

---

## Decision Table 1: Bowler Selection & Consecutive Over Eligibility
- **Objective**: Verify whether a selected bowler can legally bowl the upcoming delivery.
- **Conditions**:
  - $C_1$: Bowler is a member of the fielding team's nominated Playing XI? (Y/N)
  - $C_2$: Bowler has legal balls remaining in quota? ($\text{balls} < 24$) (Y/N)
  - $C_3$: Bowler completed the immediately preceding over ($N-1$)? (Y/N)
- **Actions**:
  - $A_1$: Accept delivery / over assignment (HTTP `200 OK`)
  - $A_2$: Reject: Bowler not in nominated lineup (HTTP `400 Bad Request`)
  - $A_3$: Reject: Bowler quota of 4 overs exhausted (HTTP `400 Bad Request`)
  - $A_4$: Reject: Consecutive over violation (HTTP `400 Bad Request`)

| Conditions / Actions | Rule 1 | Rule 2 | Rule 3 | Rule 4 |
|---|:---:|:---:|:---:|:---:|
| **$C_1$: In Nominated Playing XI?** | **No** | Yes | Yes | Yes |
| **$C_2$: Quota Remaining ($< 24$ balls)?** | - | **No** | Yes | Yes |
| **$C_3$: Bowled Preceding Over?** | - | - | **Yes** | **No** |
| **$A_1$: Allow Delivery** | - | - | - | **EXECUTE** |
| **$A_2$: Error: Not in Lineup** | **EXECUTE** | - | - | - |
| **$A_3$: Error: Quota Exhausted** | - | **EXECUTE** | - | - |
| **$A_4$: Error: Consecutive Over** | - | - | **EXECUTE** | - |

---

## Decision Table 2: 2nd Innings Outcome & Match Conclusion Rules
- **Objective**: Determine the match result and final status upon every delivery or stoppage in the second innings.
- **Conditions**:
  - $C_1$: Chasing Team Runs $\ge$ Target ($1^{\text{st}}\text{ Innings Total} + 1$)? (Y/N)
  - $C_2$: Chasing Team Wickets Fallen $== 10$ (All Out)? (Y/N)
  - $C_3$: Legal Deliveries Completed $== 120$ (20 Overs Done)? (Y/N)
  - $C_4$: Chasing Team Runs $== 1^{\text{st}}\text{ Innings Total}$ (Scores Level)? (Y/N)
  - $C_5$: Match called off / abandoned? (Y/N)
- **Actions**:
  - $A_1$: Chasing Team Wins by $W$ wickets ($\text{Status} = \text{COMPLETED}$)
  - $A_2$: Defending Team Wins by $R$ runs ($\text{Status} = \text{COMPLETED}$)
  - $A_3$: Match Tied ($\text{Status} = \text{TIED}$)
  - $A_4$: Match Abandoned ($\text{Status} = \text{ABANDONED}$)
  - $A_5$: Continue Play ($\text{Status} = \text{INNINGS\_2}$)

| Conditions / Rules | Rule 1 | Rule 2 | Rule 3 | Rule 4 | Rule 5 | Rule 6 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **$C_1$: Chasing Runs $\ge$ Target** | **Yes** | No | No | No | No | - |
| **$C_2$: Wickets Fallen $== 10$** | - | **Yes** | **Yes** | No | No | - |
| **$C_3$: Overs Done (120 Balls)** | - | - | - | **Yes** | No | - |
| **$C_4$: Scores Level** | - | No | **Yes** | No | - | - |
| **$C_5$: Match Abandoned** | - | - | - | - | - | **Yes** |
| **$A_1$: Chasing Team Wins** | **EXECUTE** | - | - | - | - | - |
| **$A_2$: Defending Team Wins** | - | **EXECUTE** | - | **EXECUTE** | - | - |
| **$A_3$: Match Tied** | - | - | **EXECUTE** | - | - | - |
| **$A_4$: Match Abandoned** | - | - | - | - | - | **EXECUTE** |
| **$A_5$: Continue Innings** | - | - | - | - | **EXECUTE** | - |

---

## Decision Table 3: Tournament Standings Points Allocation
| Match Conclusion State | Team A Points Awarded | Team B Points Awarded | Criteria |
|---|:---:|:---:|---|
| **Team A Wins** | 2 | 0 | Winner receives 2 points; Loser receives 0 |
| **Team B Wins** | 0 | 2 | Winner receives 2 points; Loser receives 0 |
| **Match Tied** | 1 | 1 | Scores level at conclusion; 1 point each |
| **Match Abandoned / NR** | 1 | 1 | Incomplete match; 1 point each |
