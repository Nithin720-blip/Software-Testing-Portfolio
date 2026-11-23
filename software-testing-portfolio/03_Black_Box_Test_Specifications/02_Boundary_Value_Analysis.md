# Boundary Value Analysis (BVA) Specification
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: ISO/IEC/IEEE 29119 Software Testing Standards  
**Scope**: Extreme value, boundary transitions, and off-by-one verification  

---

## 1. Parameter: Player Age ($[15, 50]$)
- **Minimum Boundary**: $15$
- **Maximum Boundary**: $50$
- **Testing Approach**: 2-Value & 3-Value Boundary Points ($\text{Min}-1, \text{Min}, \text{Min}+1, \text{Nominal}, \text{Max}-1, \text{Max}, \text{Max}+1$)

| Test Case ID | Test Value | Boundary Classification | Expected HTTP Status | Expected System Response |
|---|:---:|---|:---:|---|
| **BVA-AGE-01** | 14 | Min - 1 (Invalid) | `422` | Validation error: Age must be $\ge 15$ |
| **BVA-AGE-02** | 15 | Min Boundary (Valid) | `201` | Player profile successfully created |
| **BVA-AGE-03** | 16 | Min + 1 (Valid) | `201` | Player profile successfully created |
| **BVA-AGE-04** | 30 | Nominal (Valid) | `201` | Player profile successfully created |
| **BVA-AGE-05** | 49 | Max - 1 (Valid) | `201` | Player profile successfully created |
| **BVA-AGE-06** | 50 | Max Boundary (Valid) | `201` | Player profile successfully created |
| **BVA-AGE-07** | 51 | Max + 1 (Invalid) | `422` | Validation error: Age must be $\le 50$ |

---

## 2. Parameter: Player Jersey Number ($[1, 99]$)
- **Minimum Boundary**: $1$
- **Maximum Boundary**: $99$

| Test Case ID | Test Value | Boundary Classification | Expected HTTP Status | Expected System Response |
|---|:---:|---|:---:|---|
| **BVA-JRS-01** | 0 | Min - 1 (Invalid) | `422` | Validation error: Jersey must be $\ge 1$ |
| **BVA-JRS-02** | 1 | Min Boundary (Valid) | `201` | Jersey assigned successfully |
| **BVA-JRS-03** | 2 | Min + 1 (Valid) | `201` | Jersey assigned successfully |
| **BVA-JRS-04** | 50 | Nominal (Valid) | `201` | Jersey assigned successfully |
| **BVA-JRS-05** | 98 | Max - 1 (Valid) | `201` | Jersey assigned successfully |
| **BVA-JRS-06** | 99 | Max Boundary (Valid) | `201` | Jersey assigned successfully |
| **BVA-JRS-07** | 100 | Max + 1 (Invalid) | `422` | Validation error: Jersey must be $\le 99$ |

---

## 3. Parameter: Team Registered Squad Size ($[0, 18]$)
- **Gradual Building Minimum**: $0$
- **Eligibility Minimum for Lineup**: $11$
- **Maximum Squad Capacity**: $18$

| Test Case ID | Squad Count | Action / Test Target | Expected HTTP Status | Expected System Response |
|---|:---:|---|:---:|---|
| **BVA-SQD-01** | 0 | Create team with empty squad | `201` | Team created with `squad_count = 0` |
| **BVA-SQD-02** | 10 | Attempt match Playing XI submission | `400` | Rejected: Squad has $< 11$ players |
| **BVA-SQD-03** | 11 | Attempt match Playing XI submission | `200` | Accepted: Squad has $\ge 11$ players |
| **BVA-SQD-04** | 17 | Register 18th player | `201` | Squad now at 18 |
| **BVA-SQD-05** | 18 | Register 19th player | `400` | Rejected: Squad capacity (18) reached |

---

## 4. Parameter: Bowler Legal Balls Quota ($[0, 24]$ Balls in T20)
- **Quota**: Exactly 4 overs $= 24$ legal balls.

| Test Case ID | Balls Bowled | Overs Display | Boundary Classification | Expected System Response |
|---|:---:|:---:|---|---|
| **BVA-BWL-01** | 0 | `0.0` | Min boundary | Bowler ready to begin over |
| **BVA-BWL-02** | 1 | `0.1` | Min + 1 | 1st legal delivery recorded |
| **BVA-BWL-03** | 23 | `3.5` | Max - 1 | 1 legal ball remaining in quota |
| **BVA-BWL-04** | 24 | `4.0` | Max boundary | Full 4 overs complete; quota exhausted |
| **BVA-BWL-05** | 25 | `4.1` | Max + 1 (Invalid) | `400 Bad Request`: Quota exceeded |

---

## 5. Parameter: Innings Legal Balls Quota ($[0, 120]$ Balls in T20)
- **Quota**: Exactly 20 overs $= 120$ legal balls.

| Test Case ID | Balls Bowled | Overs Display | Boundary Classification | Expected System Response |
|---|:---:|:---:|---|---|
| **BVA-INN-01** | 0 | `0.0` | Min boundary | Innings commences |
| **BVA-INN-02** | 1 | `0.1` | Min + 1 | Over 0.1 recorded |
| **BVA-INN-03** | 119 | `19.5` | Max - 1 | Penultimate ball of 20th over |
| **BVA-INN-04** | 120 | `20.0` | Max boundary | 20 overs completed; innings automatically closes |
| **BVA-INN-05** | 121 | `20.1` | Max + 1 (Invalid) | `400 Bad Request`: Innings already closed |
