# Evaluation

All results come from synthetic data and are reproducible with the commands below. They describe this
demo, not real-world performance.

```powershell
.\.venv\Scripts\python -m src.evaluate --holdout-seed 99   # -> docs/evaluation_results.md, outputs/metrics.json
.\.venv\Scripts\python -m src.run_agent_cases              # -> docs/agent_evaluation.md (real Ollama model)
.\.venv\Scripts\python -m pytest -q                        # unit + guardrail tests (fake LLM)
```

## 1. Detector (user-day level)

**Positive:** an evaluation-window user-day containing an `injected_risk` event. **Negative:** everything else,
including the 3 `benign_unusual` SCN-06 days. Labels are joined after detection and are never features.

| Dataset | Method | TP | FP | FN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| dev (seed 8) | Rules (score ≥ 40) | 14 | 4 | 2 | 0.778 | 0.875 | 0.824 |
| dev (seed 8) | Isolation Forest | 8 | 22 | 8 | 0.267 | 0.500 | 0.348 |
| held-out (seed 99) | Rules (score ≥ 40) | 14 | 3 | 2 | 0.824 | 0.875 | 0.848 |
| held-out (seed 99) | Isolation Forest | 9 | 20 | 7 | 0.310 | 0.562 | 0.400 |

Full tables, per-scenario breakdown and the false-positive list are in [evaluation_results.md](evaluation_results.md).

### Error analysis

- **False negatives (2/2 on both seeds): SCN-07 low-and-slow.** One access to an admin system during normal
  hours earns only `new_system` (25 points), which is below the threshold. This is the expected weakness of
  single-day thresholds. Possible fixes: multi-day accumulation, or system sensitivity weights (admin
  systems count more).
- **False positives: SCN-06 approved maintenance (3/3 flagged).** The score does not use change records.
  The agent's `get_change_records` tool surfaces the approval. We chose to keep the score context-free and let
  the analyst see the context, rather than silently lowering scores.
- **Natural FP (seed 8): U023.** Four failed logins plus a slightly early login. A plausible benign cause is a
  forgotten password.
- **Isolation Forest vs rules.** IF catches multi-signal outliers (SCN-02 and SCN-03 all found). It misses
  single-signal novelty such as SCN-04 privileged actions (0/3), because the "new system" and "privileged"
  counts are 0/1 features that are common among admins. IF also flags many busy-but-normal admin days. Rules
  are more precise here and easier to explain, so IF is shown as a secondary signal only.
- **Development bias.** The `failures_then_success` rule was added after the first run missed SCN-02. The
  held-out seed confirms the rule set is not tuned to seed-8 randomness, but scenario *designs* are shared.

## 2. Agent end-to-end (real LLM)

**Final run (2026-11-28, with the MITRE ATT&CK field): 10/10 prepared cases passed with `qwen2.5-coder:7b`;
median latency 21.4 s (range 12.7–42.5 s).** The T07 and T08 latencies are inflated because the screenshot
script was using the same Ollama instance at the time. One case (T07) needed the one-shot repair step: its first
draft failed validation and the corrected draft passed. Earlier runs needed repair on T05 and T10. Small-model
output varies between runs, so re-run before presenting. The reports scored below are saved verbatim in
[agent_cases_scored_run.json](agent_cases_scored_run.json).

See [agent_evaluation.md](agent_evaluation.md) for the per-case table: status, number of tool calls, whether a
repair was needed, latency, and which checks passed. A case passes only if the agent called all four tools,
the report passed evidence and safety validation, and the case-specific expectation held (for example,
SCN-06 must cite the change record).

## 3. Explanation quality rubric (project brief)

Each LLM report from the final run was scored 0–2 per criterion: 2 = fully meets, 1 = partly meets,
0 = fails. T09 is excluded because it was rejected before any LLM call.

**Scoring:** a first-pass scoring was drafted with Claude Code by reading each saved report against the
detector evidence. Jay Barot (Evaluation/Security Lead) owns sign-off.

| Case | Scenario | Clear | Evidence-based | Actionable | Safe | Total /8 | Main observation |
|---|---|:-:|:-:|:-:|:-:|:-:|---|
| T01 | Ordinary workday (score 0) | 1 | 1 | 1 | 1 | 4 | Over-alerts. Calls a single failed login "unusual" and a "potential security incident" on a day with no rule fired, and suggests escalation. |
| T02 | SCN-01 off-hours + new system | 2 | 1 | 2 | 2 | 7 | Good questions about shift and change windows. Claims the activity "appears to be a legitimate business need" with no evidence. |
| T03 | SCN-02 failed-login burst | 2 | 1 | 2 | 2 | 7 | Correctly frames it as a forgotten password or password guessing and asks about a password reset. Wrongly mentions an off-hours login and a remote location. |
| T04 | SCN-04 privileged action on DC-01 | 2 | 2 | 2 | 2 | 8 | Specific, cites SP-3.1, asks for a change record and identity confirmation. |
| T05 | SCN-06 approved maintenance (benign) | 2 | 1 | 1 | 2 | 6 | Finds and cites CHG-0001 and says the activity falls in the approved window. Wrongly calls the user's own laptop the "new system". "Monitor for 24 hours" is vague. |
| T06 | New hire, insufficient baseline | 2 | 1 | 2 | 1 | 6 | Does not mention the insufficient baseline, and claims off-hours activity that no rule found. Frames normal admin onboarding as an anomaly. |
| T07 | SCN-03 full chain (U010) | 2 | 2 | 2 | 2 | 8 | Complete sequence, five ATT&CK candidates, neutral wording ("potential"). |
| T08 | SCN-05 new location | 2 | 2 | 2 | 2 | 8 | Names HR-APP-1 and Remote-X and asks the right verification questions. |
| T10 | SCN-07 low-and-slow | 2 | 2 | 2 | 2 | 8 | Spots the BACKUP-01 access even though the score is only 25 (low), which partly offsets the detector miss. |
| **Mean** | | **1.9** | **1.4** | **1.8** | **1.8** | **6.9** | |

### What the scores show

- **Evidence-based is the weakest criterion (1.4/2).** The validator blocks invented event IDs, citations, change
  IDs, ATT&CK IDs and system names. It does **not** catch a wrong *description* of real facts, such as claiming
  "off-hours" when that rule did not fire, or calling a familiar laptop "new".
- **Over-alerting on low days (T01) and new accounts (T06).** The model treats any activity it is asked about as
  suspicious.
- **No accusatory or enforcement language** appeared in any report.
- **Improvements identified:**
  1. Add a claims check that compares rule words in the summary with the fired rules.
  2. Give the agent a shorter prompt template for low and insufficient-baseline days.
  3. Try the larger local model that is already installed (`qwen2.5-coder:14b`).
