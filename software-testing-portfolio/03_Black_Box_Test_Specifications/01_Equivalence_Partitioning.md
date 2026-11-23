# Equivalence Partitioning (EP) Specification
**Project**: Cricket Match Management System (T20 Format)  
**Standard**: ISO/IEC/IEEE 29119 Software Testing Standards  
**Scope**: Input domain partitioning for deterministic and edge-case behaviors  

---

## 1. Feature: Player Age Validation
**Specification**: Legal cricket playing age is between 15 and 50 years inclusive ($15 \le \text{Age} \le 50$).

### Equivalence Classes
| Class ID | Description | Partition Type | Representative Value | Expected System Behavior |
|:---:|---|:---:|:---:|---|
| **EP-AGE-01** | $\text{Age} < 15$ | Invalid (Underage) | 10 | HTTP `422 Unprocessable Entity` |
| **EP-AGE-02** | $15 \le \text{Age} \le 50$ | **Valid** (Eligible) | 28 | HTTP `201 Created` |
| **EP-AGE-03** | $\text{Age} > 50$ | Invalid (Overage) | 58 | HTTP `422 Unprocessable Entity` |
| **EP-AGE-04** | Non-integer (String/Float/Null) | Invalid (Type) | `"twenty"` | HTTP `422 Unprocessable Entity` |

---

## 2. Feature: Team Short Code Validation
**Specification**: Team short code must be exactly 3 uppercase alphabetic characters (`^[A-Z]{3}$`).

### Equivalence Classes
| Class ID | Description | Partition Type | Representative Value | Expected System Behavior |
|:---:|---|:---:|:---:|---|
| **EP-CODE-01** | Length $< 3$ characters | Invalid | `"MI"` | HTTP `422 Unprocessable Entity` |
| **EP-CODE-02** | Exactly 3 uppercase letters | **Valid** | `"CSK"`, `"RCB"` | HTTP `201 Created` |
| **EP-CODE-03** | Length $> 3$ characters | Invalid | `"CSKK"` | HTTP `422 Unprocessable Entity` |
| **EP-CODE-04** | Lowercase / Numbers / Special Chars | Invalid | `"csk"`, `"C12"`, `"C#K"` | HTTP `422 Unprocessable Entity` |

---

## 3. Feature: Playing XI Lineup Player Count
**Specification**: Each team must submit exactly 11 players for the Playing XI before the toss.

### Equivalence Classes
| Class ID | Description | Partition Type | Representative Value | Expected System Behavior |
|:---:|---|:---:|:---:|---|
| **EP-LIN-01** | Squad count $< 11$ players | Invalid (Understaffed) | 9 players | HTTP `400 Bad Request` |
| **EP-LIN-02** | Exactly 11 nominated players | **Valid** | 11 players | HTTP `200 OK` |
| **EP-LIN-03** | Squad count $> 11$ players | Invalid (Overstaffed) | 12 players | HTTP `400 Bad Request` |
| **EP-LIN-04** | Duplicate player IDs in lineup | Invalid (Non-unique) | 11 with duplicate | HTTP `400 Bad Request` |

---

## 4. Feature: Bowler Innings Quota in T20
**Specification**: A bowler can deliver at most 4 overs (24 legal balls) in a T20 match.

### Equivalence Classes
| Class ID | Description | Partition Type | Representative Value | Expected System Behavior |
|:---:|---|:---:|:---:|---|
| **EP-BWL-01** | $0 \le \text{Balls} \le 24$ | **Valid** | 12 balls (2 overs) | HTTP `200 OK` (Delivery recorded) |
| **EP-BWL-02** | $\text{Balls} > 24$ | Invalid (Exceeded) | Attempting 25th ball | HTTP `400 Bad Request: Bowler quota exhausted` |

---

## 5. Feature: User Registration Role Guard
**Specification**: Public self-registration is allowed only for `VIEWER` and `SCORER`. `ADMIN` is strictly rejected.

### Equivalence Classes
| Class ID | Description | Partition Type | Representative Value | Expected System Behavior |
|:---:|---|:---:|:---:|---|
| **EP-AUTH-01** | `role == "VIEWER"` | **Valid** | `"VIEWER"` | HTTP `201 Created` |
| **EP-AUTH-02** | `role == "SCORER"` | **Valid** | `"SCORER"` | HTTP `201 Created` |
| **EP-AUTH-03** | `role == "ADMIN"` | Invalid (Privilege Escalation)| `"ADMIN"` | HTTP `422 Unprocessable Entity` |
| **EP-AUTH-04** | Invalid role name | Invalid (Enum) | `"SUPERUSER"` | HTTP `422 Unprocessable Entity` |
