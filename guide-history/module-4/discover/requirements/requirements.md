# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent to a manager, using three finance rules applied in pure Python code. The function accepts all its inputs as arguments (no external calls, files, database, or clock), which makes it testable and trustworthy.

## Functional Requirements

### FR-1: Check FIN-001 meal limit by grade
The function checks if the claim amount is at or under the meal limit for the employee's grade. The limits are: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade is empty or not found in the rules, the check fails and the claim goes to manager review.

**Test:** A claim for ₹2,500 by a grade 3 employee passes. A claim for ₹2,501 by a grade 3 employee goes to manager_review.

### FR-2: Check FIN-003 deadline (30 days)
The function checks if the expense date is within 30 calendar days of today. Parse the expense_date string (YYYY-MM-DD) to a date object, then calculate `(today - expense_date).days`. If the result is 30 or less, the check passes. If 31 or more, it fails and the claim is refused with decided_by "FIN-003".

**Test:** An expense from 30 days ago passes. An expense from 31 days ago is refused by FIN-003.

### FR-3: Check FIN-008 duplicate detection
The function checks if an earlier claim has the same vendor and expense date. Build a set of `(normalized_vendor, expense_date)` pairs once from `earlier_claims`, where normalized means lowercase with multiple spaces collapsed to single spaces. Then check if the current claim's normalized vendor and date are in that set. If found, refuse the claim with decided_by "FIN-008".

**Test:** A claim with vendor "Cafe  Aroma " and date "2026-12-07" is refused if an earlier claim has vendor "CAFE AROMA" and the same date. A claim with the same vendor but a different date is not a duplicate.

### FR-4: Return the decision and all checks
Return a dict with:
- `decision`: "approved" (all three rules pass), "refused" (FIN-008 or FIN-003 fails), or "manager_review" (anything else, like over the meal limit or no known limit for the grade).
- `decided_by`: "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused (FIN-008 wins if both fail), or "" for manager_review.
- `checks`: a list of three dicts, one per rule, each with `rule_id`, `name`, `checked` (the actual values compared), and `passed` (True or False).

**Test:** Every decision includes all three checks showing what was compared and whether each passed.

## Guardrails

### GR-1: Anything not clearly fine goes to manager_review, never to approval
If the meal limit check fails (over the limit, or no limit known for the grade), the decision is "manager_review", not "approved". Only a claim that passes all three rules is approved. This prevents accidental approval of claims that need human judgment.

**How enforced:** Check the grade against the meal_limit dict. If the grade is not found or is empty, fail the FIN-001 check and set decision to "manager_review".

### GR-2: The function is pure (no external dependencies)
The function has no AI calls, file reads, database queries, or clock access. It receives everything it needs as arguments, which makes it deterministic and easy to test: same inputs always give the same output.

**How enforced:** The function signature is `decide_claim(claim, rules, earlier_claims, today)`. All data comes in as arguments. Use only the datetime.date methods for date arithmetic.

### GR-3: Date comparison uses date objects, not strings
Comparing dates as strings can give wrong results (for example, "2026-12-02" > "2026-11-30" as strings but the first is earlier). Parse the expense_date string to a date object using `date.fromisoformat()`, then do the arithmetic.

**How enforced:** Call `date.fromisoformat(claim["expense_date"])` at the start, then use `(today - expense_date).days` for the age check.

### GR-4: Duplicate detection is efficient (one set built once, then lookups)
Building a set of (vendor, date) pairs from earlier_claims takes linear time. Each lookup in that set is then constant time, so the function scales well even if an employee has filed many claims.

**How enforced:** Build the set once: `{(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}`. Then check membership: `if (normalized_vendor, claim_date) in earlier_set`.

## Testing Strategy

- **Unit tests** (`tests/test_module4.py`): 11 tests covering each rule individually, edge cases (exactly at the limit, 30 vs 31 days), duplicate detection with normalization, priority when multiple rules fail, and the structure of the returned checks.
- **Integration test** (ask.py with RC-14.png): File a receipt through the chat page and confirm it's approved automatically, testing the full flow from photo to decision.
- **Code quality** (check.py): Linting and type checks to ensure the code is clean and maintainable.
