# Module 3a: Execution Plan

## Overview

This module adds one tool to the MCP server. The work is straightforward: read a CSV file, filter by employee ID, sort by date, and return JSON. The critical part is the security pattern—the asker's identity comes from the system, not from the AI model.

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool function after the `search_handbook` tool (around line 48).

**Why:** This is where all MCP tools live. The new tool follows the same pattern as `search_handbook`.

**What it does:**
- Read the asker's ID from `ctx.request_context.meta.asker_id`
- If no asker, raise a `ValueError` with "No asker in request context"
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter rows where `employee_id` matches the asker
- Exclude the `decided_by` field from each claim
- Sort by `submitted_on` descending (newest first)
- Convert `amount` from string to int
- Return as JSON string

## Files that stay unchanged

- `tests/test_module3a.py` (locked test file)
- `mcp_runtime.py` (already passes `asker_id` in `_meta`)
- `data/expense_claims.csv` and `data/employees.csv` (data files)
- `handler.py`, `main.py`, `gemini_client.py` (the desk doesn't use this tool yet; that's Module 3b)
- `pyproject.toml` (mcp 1.30.0 is already pinned)

## Tests to run

### During development:
1. `uv run pytest tests/test_module3a.py` - run after writing the tool to catch issues early

### Final verification:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list EXP-0033 only
3. `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027
4. `uv run check.py` - all checks must pass

## What we will NOT do

- **No changes to the desk itself** (`handler.py`, `main.py`). Module 3b adds the agent that decides when to call this tool.
- **No new CSV files or data**. The existing `expense_claims.csv` has all the test data.
- **No schema validation beyond empty inputs**. If the CSV is malformed, Python's csv module will handle it.
- **No caching or performance optimization**. Reading a small CSV on every call is fine for a laptop demo.
- **No filtering by status**. The tool returns all claims (approved, pending, rejected) for the employee.

## Estimated scope

This is one unit of work:
- Add ~40 lines to `server.py` (import csv, define Pydantic model, write tool function)
- Run tests: ~30 seconds

Total time: 10-15 minutes of coding, plus testing.
