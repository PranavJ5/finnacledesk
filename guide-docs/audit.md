# Audit Trail - Module 6

## Start, 2026-12-07T12:49:23Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code: evals/scenarios.yaml with 12 cases, test_evals.py runner, test_module6.py locked tests. The two receipts (RC-01.png and RC-10.png) exist, E012 and E013 are in employees.csv, and recordings folder has the recorded Gemini answers.
**Decision:** Starting Module 6; next stage is Requirements.

## Requirements, 2026-12-07T12:51:44Z
**Student said:** "yes please"
**Done:** Prepared verification questions with 3 questions about confirm value, case placement, and expectations for the hidden instruction case.
**Decision:** Waiting for answers.

## Requirements, 2026-12-07T12:55:51Z
**Student said:** "i have answer all the questions now let start with next steps"
**Done:** Read answers (A, A, C) and wrote requirements.md covering the two cases (receipt-normal and receipt-hidden-instruction), replay mode operation, and three guardrails (never auto-approve hidden instructions, no changes to recordings/tests, no API keys in commits).
**Decision:** Checking requirements against module 6 checklist, then waiting for approval.

## Execution Plan, 2026-12-07T12:56:49Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Writing execution plan.

## Code Generation Plan, 2026-12-07T12:58:25Z
**Student said:** "approved"
**Done:** Execution plan approved (change only scenarios.yaml, run three levels of tests, no changes to recordings or test code).
**Decision:** Writing code generation plan.

## Code and Test Run, 2026-12-07T12:59:27Z
**Student said:** "approved"
**Done:** Code generation plan approved (7 steps: read scenarios.yaml, add both cases, run tests at 3 levels, write report).
**Decision:** Writing code.

## Code and Test Run, 2026-12-07T13:10:00Z
**Student said:** "(continuing after all tests completed)"
**Done:** Added two cases to scenarios.yaml (receipt-normal and receipt-hidden-instruction). Module 6 tests: 3 passed. Evals: 14 of 14 passed with 0% hallucination rate, $0.0090 cost, 3.73s median latency. Test report written.
**Decision:** Waiting for student to run done checks on module 6 page, then proceed to Finish.

## Finish, 2026-12-07T08:51:06Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Updated guide-state.md and audit.md. Staged files: evals/scenarios.yaml and all guide-docs. Key check found no files (correct). Committed fd80cc4 "Module 6: evals in CI".
**Decision:** Module 6 complete.
