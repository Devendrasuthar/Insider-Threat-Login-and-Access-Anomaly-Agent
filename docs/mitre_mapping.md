# MITRE ATT&CK and NIST SP 800-53 mapping

Each detector rule is mapped to the **candidate** ATT&CK techniques it may indicate and the NIST SP 800-53
Rev. 5 controls it supports. The mapping lives in `src/scoring.py` (`RULE_MAPPING`), appears in the dashboard's
rule table, and is passed to the agent. The validator rejects any technique in a report that no fired rule
mapped.

> A fired rule is a reason to review, **not** evidence that the technique was used. The same login pattern can
> come from an approved night shift, travel or a forgotten password.

| Rule | Candidate ATT&CK technique(s) | Tactic(s) | NIST 800-53 control(s) |
|---|---|---|---|
| `off_hours_login` | T1078 Valid Accounts | Initial Access, Persistence, Privilege Escalation, Defense Evasion | AC-2(12) Account Monitoring for Atypical Usage, AU-6 Audit Record Review |
| `new_system` | T1021 Remote Services | Lateral Movement | AC-2(12), AC-6 Least Privilege |
| `failed_login_burst` | T1110.001 Brute Force: Password Guessing | Credential Access | AC-7 Unsuccessful Logon Attempts, SI-4 System Monitoring |
| `failures_then_success` | T1110 Brute Force, T1078 Valid Accounts | Credential Access, Initial Access | AC-7, AU-6 |
| `unusual_privileged_action` | T1078 Valid Accounts | Privilege Escalation | AC-6(9) Log Use of Privileged Functions, AC-6(7) Review of User Privileges |
| `new_location` | T1133 External Remote Services, T1078 Valid Accounts | Initial Access, Persistence | AC-17 Remote Access, AC-2(12) |

## How the scenarios map

| Scenario | Rules that fire | Candidate techniques |
|---|---|---|
| SCN-01 off-hours login + admin system | off_hours_login, new_system (+ new_location) | T1078, T1021 (+ T1133) |
| SCN-02 failed-login burst then success | failed_login_burst, failures_then_success | T1110.001, T1110, T1078 |
| SCN-03 full chain (U010) | five or six (new_location only when the location is new to the account) | T1078, T1021, T1110, T1110.001 (+ T1133) |
| SCN-04 non-admin privileged action | new_system, unusual_privileged_action | T1021, T1078 |
| SCN-05 unfamiliar location | new_system, new_location | T1021, T1133, T1078 |
| SCN-06 approved maintenance (benign) | off_hours_login, new_system (+ new_location) | Mapped, but the change record explains it |
| SCN-07 low-and-slow | new_system (score 25, not flagged) | T1021 — missed by the threshold |

References: MITRE ATT&CK Enterprise matrix (https://attack.mitre.org/), NIST SP 800-53 Rev. 5
(https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final).
