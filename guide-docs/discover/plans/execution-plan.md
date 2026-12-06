# Module 4: Execution Plan

## Files to Change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation. This is the only file that changes.

## Implementation Order

### 1. Parse and normalize inputs
- Parse the expense_date string to a date object using `date.fromisoformat()`
- Normalize the claim's vendor name (lowercase, collapse multiple spaces to single spaces)
- Extract the employee's grade and claim amount

### 2. Build the duplicate detection set
- Create a set of `(normalized_vendor, expense_date)` tuples from earlier_claims
- Normalize each vendor in earlier_claims the same way (lowercase, collapse spaces)

### 3. Apply the three rules in order
- **FIN-001**: Check if the grade exists in rules["meal_limit"]. If yes, check if amount <= limit. If the grade is missing or empty, the check fails.
- **FIN-003**: Calculate `(today - expense_date).days`. Pass if <= 30, fail if >= 31.
- **FIN-008**: Check if `(normalized_vendor, expense_date_str)` is in the earlier_claims set.

### 4. Build the checks list
Create a list of three check dicts, each with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: descriptive name like "Meal limit for grade", "Within 30 days", "Not a duplicate"
- `checked`: the actual values compared (e.g., "₹2,500 against limit of ₹2,500 for grade 3")
- `passed`: True or False

### 5. Determine the decision and decided_by
- If all three checks pass: `decision = "approved"`, `decided_by = "AUTO-001"`
- If FIN-008 fails (duplicate): `decision = "refused"`, `decided_by = "FIN-008"` (this takes priority over FIN-003)
- Else if FIN-003 fails (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
- Else (FIN-001 fails, meaning over limit or no limit for grade): `decision = "manager_review"`, `decided_by = ""`

### 6. Return the result dict
Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

## Tests to Run

1. `uv run pytest tests/test_module4.py` - all 11 tests for the decide_claim function
2. `uv run pytest` - all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - integration test
4. `uv run check.py` - linting and type checks

## What We Will Not Do

- Change any other files (the given files are locked)
- Add new rules beyond the three specified (FIN-001, FIN-003, FIN-008)
- Add error handling for invalid inputs (the function assumes valid inputs as per the contract)
- Add logging or debugging output (the function is pure, returns only the result dict)
- Modify the locked test file `tests/test_module4.py`
