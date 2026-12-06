# Module 4: Code Generation Plan

## Steps

- [x] **Step 1:** Create a helper function `_normalize_vendor(vendor: str) -> str` that converts the vendor name to lowercase and collapses multiple spaces to single spaces using `" ".join(vendor.split())`.

- [x] **Step 2:** Parse the claim's expense_date string to a date object: `expense_date = date.fromisoformat(claim["expense_date"])`.

- [x] **Step 3:** Build the duplicate detection set by iterating over earlier_claims and creating tuples of (normalized_vendor, expense_date): `earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

- [x] **Step 4:** Initialize an empty list for checks: `checks = []`.

- [x] **Step 5:** Implement FIN-001 (meal limit check):
  - Get the grade from the claim: `grade = claim.get("grade", "")`.
  - Look up the limit in rules: `limit = rules["meal_limit"].get(grade)`.
  - If limit exists, check if `claim["amount"] <= limit`. Pass if true, fail if false.
  - If limit is None (grade not found or empty), the check fails.
  - Build the check dict with rule_id="FIN-001", name="Meal limit for grade", checked showing the amount and limit (or "no limit for grade"), and passed status.
  - Append to checks list.

- [x] **Step 6:** Implement FIN-003 (deadline check):
  - Calculate age in days: `age_days = (today - expense_date).days`.
  - Get max_age from rules: `max_age = rules["max_age_days"]`.
  - Pass if `age_days <= max_age`, fail otherwise.
  - Build the check dict with rule_id="FIN-003", name="Within 30 days", checked showing the age and limit, and passed status.
  - Append to checks list.

- [x] **Step 7:** Implement FIN-008 (duplicate check):
  - Normalize the claim's vendor: `normalized_vendor = _normalize_vendor(claim["vendor"])`.
  - Check if `(normalized_vendor, claim["expense_date"])` is in earlier_set.
  - Pass if not found (not a duplicate), fail if found.
  - Build the check dict with rule_id="FIN-008", name="Not a duplicate", checked showing vendor and date, and passed status.
  - Append to checks list.

- [x] **Step 8:** Determine decision and decided_by:
  - Check if FIN-008 failed (duplicate): if so, `decision = "refused"`, `decided_by = "FIN-008"`.
  - Else check if FIN-003 failed (deadline): if so, `decision = "refused"`, `decided_by = "FIN-003"`.
  - Else check if all three checks passed: if so, `decision = "approved"`, `decided_by = "AUTO-001"`.
  - Else (FIN-001 failed): `decision = "manager_review"`, `decided_by = ""`.

- [x] **Step 9:** Return the result dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass.

- [x] **Step 11:** Run `uv run pytest` to verify all tests including earlier modules pass.

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify the output shows "Approved automatically (AUTO-001)".

- [x] **Step 13:** Run `uv run check.py` to verify all linting and type checks pass.
