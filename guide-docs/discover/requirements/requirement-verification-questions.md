# Requirements Verification Questions — Module 5

## 1. Token structure validation depth
When `check_token()` finds a malformed token (wrong number of parts, claim ID doesn't match `EXP-\d+`, decision isn't `approve` or `reject`, expiry isn't all digits, signature isn't 64 hex chars), which outcome should it return?

**Options:**
- A. "invalid" for all of these (recommended)
- B. Different outcomes for different malformation types (e.g., "malformed" vs "invalid")
- C. Raise an exception
- D. Other (please describe)

**Why I recommend A:** The docstring says "invalid" covers wrong form and signature mismatch. All the structural problems are "wrong form," so one outcome keeps the calling code simple.

[Answer]: A

---

## 2. Signature comparison timing
The module says use `hmac.compare_digest()` instead of `==` to prevent timing attacks (where an attacker measures how long comparison takes to guess the signature byte by byte). Should we also validate the signature length before comparing?

**Options:**
- A. Yes, check the signature is exactly 64 characters before calling `compare_digest()` (recommended)
- B. No, let `compare_digest()` handle any length mismatch
- C. Check length but still use `compare_digest()` even if lengths differ
- D. Other (please describe)

**Why I recommend A:** Validating length first is part of checking the token's structure. `compare_digest()` handles different lengths safely, but we've already decided this is "invalid" if the structure is wrong.

[Answer]: A

---

## 3. Database error handling in record_decision
If the UPDATE in `record_decision()` fails (e.g., foreign key violation, database locked), should the function catch the exception or let it propagate?

**Options:**
- A. Let the exception propagate; `approvals.py` owns the transaction and will roll back (recommended)
- B. Catch and return False (treat it as "not first click")
- C. Catch and re-raise with a custom message
- D. Other (please describe)

**Why I recommend A:** The rules say `approvals.py` manages the transaction. Any database error should bubble up so the caller can handle it (and roll back). Returning False would hide a real problem.

[Answer]: A

---

## 4. Claim ID in record_decision when not found
If `record_decision()` is called with a claim_id that doesn't exist in the database, the WHERE clause won't match any row, so `cursor.rowcount` will be 0. Should we return False (same as "already decided") or raise an error?

**Options:**
- A. Return False; the guarded UPDATE handles both cases the same way (recommended)
- B. Check if the claim exists first, raise an error if not
- C. Return a third value or enum to distinguish "not found" from "already decided"
- D. Other (please describe)

**Why I recommend A:** The function's job is "was this click first?" If the claim doesn't exist or is already decided, the answer is "no, nothing changed," which is False. The caller (approvals.py) has already validated the token and checked the claim exists, so this is a defensive case.

[Answer]: A

---

## 5. Token expiry boundary
When `check_token()` checks if a token is expired, should a token whose expiry equals `now` be considered expired?

**Options:**
- A. Yes, `now >= expires_at` means expired (recommended)
- B. No, only `now > expires_at` means expired
- C. Add a grace period (e.g., 5 seconds)
- D. Other (please describe)

**Why I recommend A:** The docstring says "now is at or after the expiry" means expired. This is the standard interpretation: a token that expires at second 1000 is not valid at second 1000.

[Answer]: A

---

## 6. Empty or whitespace-only token
If `check_token()` receives an empty string or only whitespace, what should it return?

**Options:**
- A. ("invalid", "", "") — treat it as a structural error (recommended)
- B. Raise ValueError
- C. ("expired", "", "") — any default "not ok" outcome
- D. Other (please describe)

**Why I recommend A:** An empty token doesn't have the right form (four parts separated by dots). The docstring says wrong form returns "invalid" with empty strings for claim_id and decision.

[Answer]: A

---

## Assumptions

Based on the given files and the locked tests, I'm making these assumptions:

1. **The secret key is always 32 bytes.** The tests use `b"k" * 32`, and `approvals.py` creates a 32-byte key. The signature functions will work with any key length, but we won't validate it.

2. **Claim IDs match the pattern `EXP-\d+` exactly.** The test uses "EXP-0035", and the token regex in `approvals.py` enforces this. We'll check this in `check_token()`.

3. **Decisions are only "approve" or "reject".** The tests and `approvals.py` only use these two. We'll check this in `check_token()`.

4. **The expiry is a Unix timestamp (seconds since 1970-01-01 UTC) as an integer.** The tests use values like 1_800_000_000, and `approvals.py` calls `int(_now().timestamp())`.

5. **The signature is lowercase hexadecimal.** The test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))`, so we'll use `.hexdigest()` which returns lowercase.

6. **`record_decision()` must work inside a transaction that `approvals.py` has already started.** The docstring and rules are clear: no commit, and the function is called after `BEGIN IMMEDIATE`.

7. **The status values are "manager_review" (waiting), "approved", and "rejected".** From reading `approvals.py` and `claims_store.py`, these are the relevant statuses. The guarded UPDATE only matches "manager_review".

8. **When a token is invalid or expired, the claim_id and decision in the return tuple should be what was extracted from the token (for expired) or empty strings (for invalid).** The test `test_an_expired_link_is_refused()` checks that an expired token still returns the claim_id and decision, while the other tests check that invalid tokens return `("invalid", "", "")`.
