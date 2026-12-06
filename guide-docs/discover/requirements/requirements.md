# Module 3a: Requirements

## Goal

Add a secure tool to the MCP server that lets employees retrieve their own expense claims. The tool must enforce a critical security rule: an employee sees only their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool declaration
The tool is named `get_my_expense_claims` and is registered with the MCP server using the `@mcp.tool()` decorator, following the same pattern as `search_handbook`.

**Test:** `test_the_tool_exists` checks that the tool appears in the server's tool list.

### FR2: No model-controlled inputs
The tool accepts no arguments at all. This prevents the AI model from specifying which employee's claims to retrieve. The employee identity comes from the system (the request's `_meta`), not from the model.

**Test:** `test_the_tool_takes_no_inputs` verifies that the tool's input schema has no properties.

### FR3: Read the asker from context
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker is present, the tool raises an error that includes the word "asker" in the message.

**Test:** `test_a_call_with_no_asker_is_refused` checks that a call without `_meta` fails with an error mentioning "asker".

### FR4: Filter claims by employee
The tool reads `data/expense_claims.csv` and returns only the claims where `employee_id` matches the asker's ID. If the employee has no claims (or the employee ID doesn't exist), the tool returns an empty list `[]`, not an error.

**Tests:** 
- `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033
- `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list

### FR5: Sort newest first
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**Test:** `test_claims_come_newest_first` checks that E012's claims come back as EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21).

### FR6: Return specific fields
Each claim in the returned JSON list includes these 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. The `decided_by` column from the CSV is excluded. Dates are returned in YYYY-MM-DD format (unchanged from the CSV). The `amount` field is a number (integer or float), not a string.

**Test:** `test_each_claim_has_the_described_fields` checks all 8 fields are present and that `expense_date` has the correct format.

### FR7: Tool description for the AI model
The tool's docstring describes what it returns, in language the AI model can understand: that it retrieves the calling employee's expense claims, with no input required, and lists each field and its format (dates as YYYY-MM-DD, amounts in rupees).

**Test:** Manual inspection of the tool description when the tests run.

### FR8: Logging
The tool logs one info-level message to standard error when called, following the pattern of `search_handbook`: `logger.info("get_my_expense_claims called by %s", asker_id)`. No output goes to standard output, which is reserved for MCP protocol messages.

**Test:** Logs appear in test output showing which employee called the tool.

## Guardrails

### G1: Identity isolation
The asker's employee ID is read from the system (`_meta`), never from the tool's arguments. This prevents the AI model from requesting another employee's claims, even if instructed by a user trying to bypass the security rule.

**How enforced:** The tool's input schema is an empty Pydantic model with no fields. The `asker_id` is retrieved with `asker_id_from(ctx)`, which reads `ctx.request_context.meta.asker_id`.

**Test:** `test_the_tool_takes_no_inputs` confirms the input schema is empty.

### G2: Fail securely
If the request has no `asker_id` in `_meta` (which shouldn't happen in normal operation), the tool raises an error rather than returning all claims or making a guess.

**How enforced:** Check if `asker_id` is `None` and raise a `ValueError` with a clear message.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails with an error when `_meta` is missing.

### G3: No secrets in output
Logging uses standard error (not standard output) to avoid breaking the MCP protocol. The log message shows the employee ID who called the tool, but not the claims data itself.

**How enforced:** Use `logger.info()` which writes to stderr by default. Don't log claim contents, only the asker's ID.

**Test:** Manual check that logs don't appear in MCP protocol messages.

## Success Criteria

1. `uv run pytest tests/test_module3a.py` passes all tests
2. `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claims
3. `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031 and EXP-0027)
4. `uv run check.py` passes every line
