# Module 3a: Requirement Verification Questions

## Question 1: Error handling for missing asker
When the tool is called without an asker_id in the request's _meta (which shouldn't happen in normal operation, but the test checks it), what error should be raised?

**Options:**
A. ValueError with message "asker_id is required"
B. RuntimeError with message "No asker in request context"
C. Any error that mentions "asker" in the message
D. PermissionError with a security message

**Recommendation:** C - The test only checks that the error happens and that "asker" appears in the message (lowercase). Any error type works as long as it's clear.

[Answer]: C

---

## Question 2: Return format for empty results
When an employee has no claims (or the employee ID doesn't exist in the data), should the tool return an empty list `[]` or raise an error?

**Options:**
A. Return an empty list `[]`
B. Raise an error saying "No claims found"
C. Return `{"claims": []}`
D. Return `None`

**Recommendation:** A - The test `test_an_unknown_employee_gets_no_claims` expects an empty list, not an error. This matches how search results usually work.

[Answer]: A

---

## Question 3: Sorting order
The requirement says "newest first". Which date field should be used for sorting?

**Options:**
A. `expense_date` (when the expense happened)
B. `submitted_on` (when the claim was submitted)
C. Either one, they should be close
D. Sort by claim_id descending

**Recommendation:** B - The test `test_claims_come_newest_first` expects E012's claims in order EXP-0031, then EXP-0027. Looking at the CSV, EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21. So "newest" means most recently submitted.

[Answer]: B

---

## Question 4: Date format in output
The CSV has dates like "2026-12-07". Should the tool return them exactly as stored, or format them differently?

**Options:**
A. Return exactly as in the CSV: "2026-12-07"
B. Convert to ISO format with time: "2026-12-07T00:00:00Z"
C. Return as Unix timestamp
D. Return as "07 Dec 2026"

**Recommendation:** A - The test checks that `expense_date` equals "2026-12-07" exactly. Keep the CSV format unchanged.

[Answer]: A

---

## Question 5: Fields to include
The CSV has these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should all of them be returned, or only some?

**Options:**
A. All fields from the CSV
B. All except `decided_by` (internal field)
C. Only the fields the test checks: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
D. Let me choose based on what seems useful

**Recommendation:** C - The test `test_each_claim_has_the_described_fields` lists exactly 8 fields. The CSV has 9 columns, so one is excluded. Looking at the test, `decided_by` isn't mentioned, so that's the one to skip.

[Answer]: C

---

## Question 6: Logging approach
The rule says "log to standard error only". What should be logged?

**Options:**
A. Log every call with the asker_id and number of claims returned
B. Log only errors
C. Log the same way `search_handbook` does: one info line with the asker
D. Don't log at all to keep it simple

**Recommendation:** C - Follow the existing pattern. The `search_handbook` tool logs `logger.info("search_handbook called by %s", asker_id_from(ctx))`. This helps with debugging without being verbose.

[Answer]: C

---

## Assumptions

Based on the test file and existing code, I'm assuming:

1. **CSV structure is stable**: The columns in `data/expense_claims.csv` won't change during this module.

2. **CSV encoding**: The file is UTF-8, like the handbook data in earlier modules.

3. **No CSV header validation**: The tool reads the CSV directly without checking if the header row matches expectations. If the file is malformed, Python's csv.DictReader will handle it.

4. **Employee ID format**: Employee IDs like "E012", "E017" are strings, not numbers. The comparison is exact string matching, case-sensitive.

5. **Amount field**: The `amount` column in the CSV is a number (integer or float). It should be returned as a number in JSON, not a string.

6. **Status values**: Status can be "approved", "pending", or other values. The tool doesn't filter by status; it returns all claims for the employee.

7. **File path**: The CSV file is at `data/expense_claims.csv` relative to the project root (where `server.py` is run from).

8. **Empty decided_by field**: When a claim is pending, the `decided_by` column might be empty. This is fine; we're excluding it from the output anyway.

Please fill in your answers or type "continue" if the recommendations look good.
