# Screenshots

Captured from the running dashboard with `python scripts/capture_screenshots.py` (real Ollama agent runs).

| File | Shows |
|---|---|
| `01_findings.png` | Findings table, Risk = Flagged (medium + high) |
| `02_u010_evidence.png` | U010 on 2026-10-29: rules with points, MITRE ATT&CK, NIST and event IDs, plus the timeline |
| `02b_u010_timeline.png` | U010 timeline: 02:05 failures → 02:08 success → ADMIN-SERVER-9 → privileged action |
| `03_agent_notes.png` | AI investigation notes for U010 that passed validation |
| `04_tool_trace.png` | The agent's real tool calls and structured JSON report |
| `05_scn06_change_record.png` | U019 on 2026-10-27 (SCN-06): the agent cites approved change record CHG-0002 |
| `06_human_review.png` | Analyst decision saved in the human review checkpoint |

To regenerate: start `python app.py`, then run `pip install -r requirements-dev.txt`,
`python -m playwright install chromium`, and `python scripts/capture_screenshots.py`.
