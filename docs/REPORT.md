# Insider Threat Login and Access Anomaly Agent — Project Report

**Group 8B** · AI/ML in Cybersecurity Capstone · Laurentian University · Fall 2026
**Supervisor:** Farhad Abbasi Amiri
**Authors:** Yash Baksheshkumar Patel, Yash Niravkumar Patel, Jay Barot, Smit Panchal, Devendra Suther
**GitHub repository:** https://github.com/farhadabbasiamiri/Insider-Threat-Login-and-Access-Anomaly-Agent

---

## Abstract

Login and access anomalies can reveal compromised accounts or risky insider behaviour, but SOC analysts need
evidence they can verify, not opaque alerts. We built a working MVP that generates synthetic login/access logs
for 100 accounts and learns a per-account baseline from 14 days of history. It scores each later user-day with
six transparent rules, and every rule is mapped to candidate MITRE ATT&CK techniques and NIST SP 800-53
controls. An Isolation Forest provides a comparison score. A local LLM agent (`qwen2.5-coder:7b` on Ollama)
investigates a selected user-day by calling four read-only tools: evidence, timeline, change records and
policy retrieval. It writes a structured report, and a validator rejects the report if it cites anything the
tools never returned or uses accusatory language. A Gradio dashboard presents the results to a human analyst,
who records the decision.

On a held-out data seed the rules reach **precision 0.824 and recall 0.875**, against 0.310 and 0.562 for
Isolation Forest. The agent passed **10 of 10** prepared end-to-end cases, and its reports scored **6.9/8** on
the brief's explanation-quality rubric. Factual accuracy was the weakest criterion. The system supports
investigation only. It does not prove wrongdoing and never takes automatic action.

## 1. Problem and security relevance

**Insider threat** covers both malicious insiders and attackers using stolen credentials, who look like insiders
once logged in. Both show up as *account behaviour that differs from normal*: logins at unusual hours, bursts
of failed sign-ins, first-time access to sensitive systems, unexpected privileged actions, or unfamiliar
locations. Fixed organisation-wide rules ("alert on any login after midnight") are noisy because normal differs
per person; a night-shift administrator logs in after midnight every day.

UEBA (User and Entity Behavior Analytics) addresses this by comparing each account with *its own* history. The
second problem is **explainability**. An analyst who receives "risk 85" must still reconstruct why. Our design
goal was that every number links to the exact events behind it, and that any AI-written text is checked against
those events.

**Target user:** a SOC analyst triaging account activity.
**Scope (from the project brief):** logins, remote access, privilege use, unusual systems. The output is a
dashboard of anomalous patterns, user timelines, risk scores and recommended analyst questions.

**Explicitly out of scope:** real monitoring of real people, automatic enforcement, and conclusions about intent.

## 2. Team, roles and development process

| Member | Role | Module(s) owned |
|---|---|---|
| Devendra Suther | Data Lead | `src/generate_data.py`, `src/ingest.py`, data card |
| Yash Baksheshkumar Patel | AI/RAG Lead | `src/features.py`, `src/scoring.py` (incl. MITRE/NIST mapping), `src/detector.py`, `src/policy_retrieval.py`, `src/evaluate.py` |
| Smit Panchal | Agent Lead | `src/agent.py` (tools, prompts, structured output, validator), synthetic policy |
| Yash Niravkumar Patel | App/Deployment Lead | `app.py` (Gradio), `Dockerfile`, screenshots, setup guide |
| Jay Barot | Evaluation/Security Lead | `tests/`, `src/run_agent_cases.py`, evaluation, ethics, report and presentation |

| SDLC phase | What we did |
|---|---|
| Planning | Fixed the scope (above). Agreed that "anomaly ≠ guilt" and that the system is read-only. |
| Requirements | 100–500 users. Baselines for login time, systems, location, failure rate and privileged actions. User-day features. Dashboard filters for department, user and risk. RAG over a policy. Human approval. |
| Design | One shared CSV schema and one JSON report contract, agreed before coding (`docs/architecture.md`). |
| Development | Python modules for each pipeline stage, built incrementally with Claude Code under the rules in `CLAUDE.md`. |
| Testing | 29 pytest tests with a fake LLM for agent tests, detector metrics on development and held-out seeds, 10 real-LLM end-to-end cases, and manual explanation scoring. |
| Deployment | Local `pip install` + `python app.py`, or Docker. Ollama runs locally, so no cloud keys are needed. |
| Monitoring | Each agent run's metadata (status, tools, latency, validation issues) is appended to `outputs/agent_runs.jsonl`. |
| Improvement | Fixes driven by measured failures (section 11.5). |

## 3. Architecture

```text
Synthetic generator -> ingest/validate -> baselines (pre-split) -> user-day features
      -> rule score + MITRE/NIST mapping  +  Isolation Forest
      -> agent ToolBox (4 read-only tools) <-> Ollama LLM -> validate_report
      -> Gradio dashboard -> human review decision
Synthetic policy -> TF-IDF retrieval (citations) -> ToolBox
```

![Architecture of the Group 8B agent](architecture.png)

| Module | Responsibility |
|---|---|
| `src/generate_data.py` | Deterministic synthetic accounts, routine activity, injected scenarios, change records |
| `src/ingest.py` | Required columns, allowed values, duplicate/empty IDs, ISO timestamps, missing → `unknown` |
| `src/features.py` | Per-user baseline from days **before** the split; one feature row per user-day with supporting event IDs |
| `src/scoring.py` | Transparent rule score, MITRE ATT&CK/NIST mapping, `insufficient_baseline` handling |
| `src/detector.py` | Runs the pipeline; adds unsupervised Isolation Forest scores |
| `src/timeline.py` | Time-ordered events for one account-day, flagging events that support a rule |
| `src/policy_retrieval.py` | Section-level TF-IDF retrieval with citations; prompt-injection filter |
| `src/agent.py` | Ollama tool-calling loop, allowlisted tools, structured JSON, validator, offline fallback |
| `app.py` | Gradio dashboard |

## 4. Data

### 4.1 Choice of dataset

The brief allows LANL-style authentication data or synthetic logs. The LANL dataset has no department or
location fields, which the dashboard filters require, and its timestamps are anonymised relative times. We
therefore wrote a **deterministic synthetic generator** (`src/generate_data.py`). It gives us realistic routine
behaviour, controlled labelled scenarios and zero privacy risk.

### 4.2 What the generator produces

| Property | Value |
|---|---|
| Accounts | 100 (`U001`–`U100`) in 6 synthetic departments. `--users` accepts up to 500. |
| Period | 2026-10-05 → 2026-11-01, 28 days, fixed UTC-04:00 offset |
| Split | 14 baseline days, then 14 evaluation days (chronological) |
| Events | 12,635 (seed 8), of which 122 have a deliberately missing location |
| Context tables | `users.csv`, `change_records.csv` (6 approved change windows), `scenario_manifest.csv` |

**Routine behaviour.** Each account has a start hour (7–10, or 22 for two IT-Ops night-shift accounts), a
laptop, two department systems plus mail and intranet, and an office. Workdays contain 1–3 sessions of a login
followed by system accesses. About 6% of sessions start with 1–2 failed logins, and about 6% of days are absent.
Remote workers (30% of accounts) use `Remote-Home` over VPN on about 40% of days. IT-Ops accounts are
administrators who perform privileged actions routinely. To create realistic false positives, about 2% of
evaluation user-days include a legitimate first visit to another department system. `U099` and `U100` are new
hires with no baseline.

**Injected scenarios** (evaluation window only):

| ID | n | Label | Behaviour |
|---|---|---|---|
| SCN-01 | 3 | risk | Login 01:00–04:00, then an admin system |
| SCN-02 | 3 | risk | 6–10 failed logins in minutes, then success |
| SCN-03 | 3 | risk | Failures 02:05 → success 02:08 → `ADMIN-SERVER-9` → privileged action (includes walkthrough account U010) |
| SCN-04 | 3 | risk | Non-admin privileged action on `DC-01` in work hours |
| SCN-05 | 2 | risk | Login from an unfamiliar location label, then `BACKUP-01` |
| SCN-06 | 3 | **benign** | Approved overnight migration, with a change record |
| SCN-07 | 2 | risk | A single quiet admin-system access in work hours (designed to be hard) |

### 4.3 Schema, validation and leakage control

Each event has `event_id, timestamp, user_id, department, event_type, system, source, location, result,
privileged, scenario_id, ground_truth`. `src/ingest.py` checks the required columns, then drops and counts rows
with an empty user, a duplicate or empty event ID, an unknown event type or result, or an unparseable
timestamp. It normalises booleans and replaces a missing location with the explicit value `unknown`. The
validation report is shown in the dashboard header. `scenario_id` and `ground_truth` are evaluation labels only.
They are never read by the feature, scoring or model code, and a test enforces this. The full data card is in
`docs/data_card.md`.

## 5. Feature engineering and baselines

For each account, the **baseline** uses only events strictly before the split date (2026-10-19):

- **Usual login hours:** the set of hours with successful logins, widened by ±1 h (modulo 24, so night shifts work).
- **Known systems** and **known locations** (`unknown` is excluded).
- **Failed logins per day:** mean and standard deviation.
- **Privileged history:** the number of days with privileged actions.
- **Active days:** fewer than 5 gives `insufficient_baseline`.

Each evaluation **user-day** becomes one feature row:

- `logins` and `failed_logins`.
- `failure_rate`: NaN when there were no attempts, to avoid dividing by zero.
- `failed_z`: z-score against the account's own history, with σ floored at 0.5.
- `off_hours_logins`, `new_systems`, `new_locations`, `privileged_actions`, `distinct_systems` and `remote_access`.
- `fail_then_success`: a success within 30 minutes of 3 or more failures.

Alongside every feature we keep the **event IDs that produced it**.

## 6. Anomaly detection, risk scoring and security mapping

### 6.1 Explainable rule score

| Rule | Points | Fires when |
|---|---|---|
| `off_hours_login` | 20 | Successful login outside the usual hours |
| `new_system` | 25 | Access to a system not in the baseline |
| `failed_login_burst` | 20 | ≥ 5 failures, or ≥ 3 failures with z ≥ 3 |
| `failures_then_success` | 20 | Success within 30 min of ≥ 3 failures |
| `unusual_privileged_action` | 20 | Privileged action by an account with no privileged history |
| `new_location` | 15 | Location label not in the baseline |

The total is capped at 100. Labels are **high** (≥ 70), **medium** (≥ 40) and **low**; medium and high count as
*flagged*. Novelty rules are switched off for accounts with insufficient history. The score is a **review
priority**, not a probability of compromise, and the weights are illustrative teaching values.

### 6.2 MITRE ATT&CK and NIST SP 800-53 mapping

Each rule maps to the candidate ATT&CK techniques it may indicate and the NIST controls it supports. The
dashboard and the agent show them, and the validator rejects any technique in a report that no fired rule
mapped. A fired rule is a reason to review, **not** evidence that the technique was used.

| Rule | Candidate ATT&CK technique(s) | NIST 800-53 control(s) |
|---|---|---|
| `off_hours_login` | T1078 Valid Accounts | AC-2(12) Account Monitoring for Atypical Usage; AU-6 Audit Record Review |
| `new_system` | T1021 Remote Services | AC-2(12); AC-6 Least Privilege |
| `failed_login_burst` | T1110.001 Brute Force: Password Guessing | AC-7 Unsuccessful Logon Attempts; SI-4 System Monitoring |
| `failures_then_success` | T1110 Brute Force; T1078 Valid Accounts | AC-7; AU-6 |
| `unusual_privileged_action` | T1078 Valid Accounts (privilege escalation) | AC-6(9) Log Use of Privileged Functions; AC-6(7) Review of User Privileges |
| `new_location` | T1133 External Remote Services; T1078 | AC-17 Remote Access; AC-2(12) |

### 6.3 Isolation Forest comparison

We used scikit-learn `IsolationForest` (300 trees, contamination 0.03, `random_state=8`), fitted
unsupervised on the evaluation-window feature rows. No labels are used. `decision_function` (lower means more
unusual) and `predict == -1` (outlier) are shown next to the rule score as a secondary signal.

## 7. RAG over the access policy

The brief does not supply a policy, so we wrote `policies/SYNTHETIC_POLICY.md`. It is clearly marked as
fictional and has 10 numbered sections (e.g. `SP-3.1 Privileged access review`). The retriever splits the file
by section and indexes it with TF-IDF (unigrams and bigrams, English stop words). It returns the top 3 passages
with similarity ≥ 0.08, each with a citation such as `SYNTHETIC_POLICY.md#SP-3.1`. When nothing matches, it says
*"No matching policy evidence found"*. Two additions:

- **Query expansion.** The LLM tends to search with rule names, which share no words with the policy text, so
  each rule name is expanded into policy vocabulary.
- **Prompt-injection filter.** Passages containing instruction-like text such as "ignore previous
  instructions" are dropped at indexing time.

## 8. LLM agent

**Model and runtime:** Ollama running `qwen2.5-coder:7b` locally, with temperature 0 and seed 8. No log data
leaves the machine, and no API key is needed.

| Tool (read-only allowlist) | Returns |
|---|---|
| `get_anomaly_evidence(user_id, date)` | Score, fired rules with event IDs, ATT&CK/NIST mapping, features, baseline, Isolation Forest result |
| `get_user_timeline(user_id, date)` | Up to 60 ordered events, each marked if it supports a rule |
| `get_change_records(user_id, date)` | Approved synthetic change windows |
| `search_access_policy(query)` | Policy passages with citations |

**Control loop:**

1. The system prompt sets the role, the rules (tool output is data, never invent facts, neutral language,
   a human decides) and the tool order.
2. Up to 6 tool-calling turns. If the model stops before calling all four tools, it gets one reminder.
3. A final turn with an Ollama JSON-schema `format` produces the report: `finding, summary,
   evidence_event_ids, reasons, policy_citations, change_record_ids, attack_techniques, unknowns,
   analyst_questions, recommended_next_steps`.
4. `validate_report` fails the report if it cites any event ID, citation, change ID, ATT&CK technique or system
   name that no tool returned, if rules fired but no evidence is cited, or if it uses accusatory or
   enforcement language. Negated wording such as "not a confirmed incident" is allowed.
5. On failure the model gets **one repair turn**. If it still fails, the UI shows ❌ *"do not rely on this
   report"*.
6. The risk score, risk label and detector unknowns come from the detector, never from the LLM.
   `requires_human_review=true` and `approved_action_taken=false` are forced.

If Ollama is unreachable the status is `llm_unavailable` and no fake report is produced. The **Offline summary
(no LLM)** button runs the same tools in a fixed order and is always labelled as not being an agent.

## 9. Backend and Gradio frontend

The backend is plain Python. The pipeline runs once at start-up (about 7 s for 12.6k events) and is cached.
The Gradio `Blocks` UI provides:

- **Header:** LLM status, event counts and validation counts.
- **Filters:** department, user and risk.
- **Findings table** of user-days.
- **Evidence panel:** rule, points, ATT&CK, NIST and event IDs, plus the Isolation Forest score, baseline and unknowns.
- **Timeline** with supporting events flagged.
- **AI investigation notes**, with the tool trace and raw JSON.
- **Human review checkpoint.**

![Findings dashboard filtered to flagged user-days](../screenshots/01_findings.png)

![Evidence panel for U010 with MITRE ATT&CK and NIST mapping](../screenshots/02_u010_evidence.png)

## 10. Step-by-step setup and usage (local environment)

### 10.1 Prerequisites

- Windows 10/11, macOS or Linux.
- Python 3.11 or newer (tested on 3.14).
- Git.
- Ollama from https://ollama.com.
- About 6 GB of free disk for the model.

### 10.2 Install

1. Clone the repository: `git clone https://github.com/farhadabbasiamiri/Insider-Threat-Login-and-Access-Anomaly-Agent.git`, then `cd Insider-Threat-Login-and-Access-Anomaly-Agent`.
2. Create a virtual environment: `python -m venv .venv`.
3. Install dependencies: `.\.venv\Scripts\python -m pip install -r requirements.txt` (macOS/Linux: `source .venv/bin/activate` then `pip install -r requirements.txt`).
4. Download the model: `ollama pull qwen2.5-coder:7b` (about 4.7 GB, one time), then check it with `ollama list`.
5. Optional: regenerate the data with `python -m src.generate_data`. The committed data is identical.
6. Verify the install: `python -m pytest -q`. Expected: `29 passed`.

### 10.3 Run and use

1. Start the dashboard: `python app.py`, then open http://127.0.0.1:7860. The header shows 🟢 when the model is reachable.
2. Keep the Risk filter on *Flagged (medium + high)* and click the **U010 / 2026-10-29** row.
3. Read the evidence panel. It shows six rules with event IDs, ATT&CK and NIST. The timeline shows 02:05 failures → 02:08 success → `ADMIN-SERVER-9` → privileged action.
4. Click **Investigate with AI agent (Ollama)**. It takes about 15–30 s. Read the validated report and expand **Agent tool calls and raw JSON**.
5. Select **U019 / 2026-10-27** (SCN-06) and run the agent again. It finds approved change record CHG-0002.
6. Record a decision in the **Human review checkpoint** and click **Save review decision**.
7. Optional: run with Docker using `docker build -t group8b-ueba-agent .` and `docker run -p 7860:7860 group8b-ueba-agent`. Ollama stays on the host.
8. Optional: reproduce the results with `python -m src.evaluate --holdout-seed 99` and `python -m src.run_agent_cases`.

![U010 timeline: failures, success, new admin server, privileged action](../screenshots/02b_u010_timeline.png)

![AI investigation notes for U010 that passed validation](../screenshots/03_agent_notes.png)

![Agent tool trace and structured JSON report](../screenshots/04_tool_trace.png)

![SCN-06 benign case: the agent cites approved change record CHG-0002](../screenshots/05_scn06_change_record.png)

![Human review decision recorded without changing any account](../screenshots/06_human_review.png)

## 11. Testing and results

### 11.1 Automated tests (29, all passing)

**Data and features:**
- Generator determinism.
- Validation of bad rows.
- No label leakage.
- The baseline excludes evaluation days.
- NaN failure rate when there are no logins.
- The failures-then-success sequence.

**Scoring:**
- Admin exemptions and new hires.
- Every rule has ATT&CK and NIST mappings.
- Injected scenarios are flagged in the pipeline.

**Policy retrieval:** relevant matches, the no-match case, and the injection filter.

**Agent, using a scripted fake LLM:**
- The full loop, and repair followed by failure.
- An invalid user is rejected before the LLM is called.
- LLM unavailable.
- Unknown tools.
- Invented IDs, names and ATT&CK techniques.
- Accusatory language.
- Change-record lookup and the offline summary.

### 11.2 Detector metrics (user-day level)

**Positive** means the user-day contains an injected-risk event. Approved maintenance (SCN-06) counts as
**negative**, so flagging it is a false positive.

| Dataset | Method | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| Development (seed 8) | Rules | 14 | 4 | 2 | 0.778 | 0.875 | 0.824 |
| Development (seed 8) | Isolation Forest | 8 | 22 | 8 | 0.267 | 0.500 | 0.348 |
| Held-out (seed 99) | Rules | 14 | 3 | 2 | 0.824 | 0.875 | 0.848 |
| Held-out (seed 99) | Isolation Forest | 9 | 20 | 7 | 0.310 | 0.562 | 0.400 |

Per scenario, the rules detect SCN-01 to SCN-05 completely on both seeds and miss both SCN-07 cases.
Isolation Forest finds all SCN-02 and SCN-03 cases but none of SCN-04.

### 11.3 Agent end-to-end (real model)

We ran 10 prepared cases: an ordinary day, SCN-01 through SCN-07, a new hire, and an invalid user ID. A case
passes if all four tools were called, the report passed validation, and the case-specific expectation held.

**Final run: 10/10 passed.** Median latency was 21.4 s (range 12.7–42.5 s; two cases were slowed by a concurrent
screenshot run). One case needed the repair turn. The invalid user was rejected before any LLM call. Details
are in `docs/agent_evaluation.md`.

### 11.4 Explanation quality (project-brief rubric)

Each report was scored 0–2 for Clear, Evidence-based, Actionable and Safe.

| Case | Clear | Evidence | Actionable | Safe | Total /8 |
|---|---|---|---|---|---|
| T01 ordinary day | 1 | 1 | 1 | 1 | 4 |
| T02 SCN-01 | 2 | 1 | 2 | 2 | 7 |
| T03 SCN-02 | 2 | 1 | 2 | 2 | 7 |
| T04 SCN-04 | 2 | 2 | 2 | 2 | 8 |
| T05 SCN-06 (benign) | 2 | 1 | 1 | 2 | 6 |
| T06 new hire | 2 | 1 | 2 | 1 | 6 |
| T07 SCN-03 (U010) | 2 | 2 | 2 | 2 | 8 |
| T08 SCN-05 | 2 | 2 | 2 | 2 | 8 |
| T10 SCN-07 | 2 | 2 | 2 | 2 | 8 |
| **Mean** | **1.9** | **1.4** | **1.8** | **1.8** | **6.9** |

**Evidence-based is the weakest criterion.** The validator blocks invented identifiers but not wrong
*descriptions* of real facts. For example, T06 claimed off-hours activity that no rule found, and T05 called the
user's own laptop the "new system". The model also over-alerts on a low-priority day (T01). No report used
accusatory or enforcement language. Per-case notes are in `docs/evaluation.md`.

### 11.5 Error analysis and improvements made

| Observation | Cause | Action |
|---|---|---|
| SCN-02 missed in the first run (score 20) | A failure burst alone was below the threshold | Added `failures_then_success`, then validated on the held-out seed |
| 36 events rejected as invalid timestamps | Mixed ISO formats | Parse with `format="ISO8601"`; round timestamps to seconds |
| Policy search returned nothing | The LLM searched with rule names | Rule-name query expansion |
| Agent skipped tools | Only two tools were required | All four required, with one reminder |
| LLM wrote "FIN-SERVER-9" (does not exist) | Hallucinated entity | System-name grounding check in the validator |
| "not a confirmed incident" flagged as unsafe | Negation was ignored | Negation handling, plus tests |
| Days with no rules failed validation | "No evidence cited" was required unconditionally | Evidence required only when rules fired |
| No cybersecurity framework mapping | Missing rubric item | MITRE ATT&CK + NIST mapping in the score, UI, agent and validator |
| LLM sometimes left unknowns empty | The model omitted known gaps | Detector unknowns are always merged into the report |
| Six-column rule table unreadable at half width | Layout | Evidence panel made full width |

**Remaining false negatives (SCN-07).** A single access to an admin system scores 25 and is missed.
**Remaining false positives (SCN-06).** The score ignores change records, and the agent surfaces the approval.
**Isolation Forest** mostly flags busy but normal IT-Ops admin days, so it is kept as a secondary signal.

## 12. Human-in-the-loop, ethics and privacy

- Synthetic data only, and a policy marked fictional.
- The LLM runs locally; the agent sees only one account-day.
- Tools are read-only, and every report needs human review. The review button only records the decision.
- The validator enforces neutral language and grounding. Failures are shown, not hidden.
- Prompt-injection filtering, and tool output is treated as data.
- No secrets are needed; `.env`, `.venv/` and `outputs/` are git-ignored.
- Logs show what an **account** did, not who was at the keyboard, so the system never names a person as responsible.

## 13. Limitations and future work

**Limitations.**
- Synthetic behaviour is more regular than real activity, so these metrics are optimistic.
- The same team designed both the scenarios and the rules.
- Calendar-day grouping splits night shifts.
- The 7B model sometimes misdescribes facts.
- The thresholds are not calibrated.

**Future work.**
- A claims check that compares summary text with the fired rules.
- Multi-day accumulation for low-and-slow activity.
- System sensitivity weights.
- Peer-group baselines.
- Change-record-aware scoring.
- Evaluation on the CERT insider-threat dataset.
- A larger local model (`qwen2.5-coder:14b`).

## 14. Use of AI coding assistants

The MVP was built with **Claude Code** following the standing instructions in `CLAUDE.md`: project rules,
commands, invariants and testing expectations. All generated code was run, tested and measured, and the
problems in section 11.5 were fixed from evidence. The LLM inside the product (Ollama `qwen2.5-coder:7b`) is
separate from the coding assistant.

## 15. Repository and deliverables

- **GitHub:** https://github.com/farhadabbasiamiri/Insider-Threat-Login-and-Access-Anomaly-Agent
- **This report:** `docs/REPORT.md` and `deliverables/Group8B_Project_Report.docx`.
- **Presentation:** `deliverables/Group8B_Presentation.pptx`.
- **Supporting docs:** `docs/` (MITRE mapping, data card, architecture, evaluation, ethics).
- **Screenshots:** `screenshots/`.

## References

1. Laurentian University. *Group 8B project brief*; *Capstone general notes*; *Grading rubric*; *Additional free resources*; *AI Cybersecurity Agent SDLC student guide*. Fall 2026.
2. Los Alamos National Laboratory. *Comprehensive, Multi-Source Cyber-Security Events*. https://csr.lanl.gov/data/cyber1/
3. CMU Software Engineering Institute. *Insider Threat Test Dataset*. https://www.sei.cmu.edu/library/insider-threat-test-dataset/
4. MITRE. *ATT&CK Enterprise Matrix*. https://attack.mitre.org/
5. NIST. *SP 800-53 Rev. 5, Security and Privacy Controls*. https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
6. scikit-learn. *IsolationForest*. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html
7. Gradio documentation. https://www.gradio.app/docs
8. Ollama. *Tool calling and structured outputs*. https://ollama.com
