# Module 4: Requirements Verification Questions

## Question 1: Date comparison for the 30-day deadline
When comparing the expense date against today to check if it's within 30 days:
- A) Count only the difference in calendar days (e.g., Dec 9 to Nov 9 is exactly 30 days)
- B) **Include today in the count (e.g., 30 days from Dec 9 goes back to Nov 10)** ← Recommended
- C) Use business days instead of calendar days
- D) Other (please describe)

**Why B:** The test shows expense_date "2026-11-09" passes when today is "2026-12-09" (exactly 30 days apart), but "2026-11-08" (31 days) fails. This means we calculate `(today - expense_date).days <= 30`.

[Answer]: B

## Question 2: Vendor normalization for duplicate detection
To normalize vendor names for comparison (ignoring capitals and extra spaces):
- A) **Convert to lowercase and collapse multiple spaces to single spaces, then compare** ← Recommended
- B) Remove all spaces completely
- C) Also remove punctuation like hyphens and periods
- D) Other (please describe)

**Why A:** The test shows "CAFE AROMA" matching "Cafe  Aroma " (with extra spaces). Simple lowercase + space normalization is enough and preserves word boundaries.

[Answer]: A

## Question 3: Order of rule evaluation when multiple rules fail
If both the duplicate rule (FIN-008) and the deadline rule (FIN-003) fail:
- A) **Duplicate (FIN-008) wins** ← Recommended
- B) Deadline (FIN-003) wins
- C) Return both as failed and let the caller choose
- D) Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that when an old duplicate exists, the decided_by is "FIN-008", not "FIN-003".

[Answer]: A

## Question 4: What "checked" should contain for each rule
For the "checked" field in each check result:
- A) A simple statement like "Within 30 days"
- B) **The actual values compared, like "₹2,501 against limit of ₹2,500"** ← Recommended
- C) Just the rule name
- D) Other (please describe)

**Why B:** The test `test_each_check_says_what_was_compared` asserts that `check["checked"]` exists and is truthy. Showing the actual values makes the check transparent and debuggable.

[Answer]: B

## Question 5: Handling expense_date format
The expense_date comes as a string in YYYY-MM-DD format:
- A) **Parse it to datetime.date using date.fromisoformat()** ← Recommended
- B) Parse it manually with datetime.strptime()
- C) Assume it's always valid and don't add error handling
- D) Other (please describe)

**Why A:** `date.fromisoformat()` is the standard way to parse ISO date strings in Python 3.7+, and the tests all use valid YYYY-MM-DD strings.

[Answer]: A

## Question 6: Structure of the checks list
Each check in the returned checks list should be:
- A) **A dict with rule_id, name, checked, and passed** ← Recommended
- B) A tuple of (rule_id, passed)
- C) A dict with additional fields like timestamp
- D) Other (please describe)

**Why A:** The docstring and tests explicitly expect `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`.

[Answer]: A

---

## Assumptions

Based on the code, tests, and task description, I'm making these assumptions:

1. **All three rules are always checked**, even if an earlier rule fails. This lets us show all the problems with a claim, not just the first one.

2. **The function is deterministic**: same inputs always give the same output, which is what makes it testable and trustworthy.

3. **Empty or missing grade** (empty string) means no known limit, so the claim goes to manager_review.

4. **Earlier claims list may be empty** for a first-time filer.

5. **Amount is always a valid positive number** in the input (validation happens before this function).

6. **Vendor and expense_date are always present** in the claim and earlier_claims (not None or missing).

Please fill in your answers above, then I'll write the requirements document.
