# Requirements — Module 5: Signed Approval Links

## Goal
Enable the manager to approve or reject claims by clicking a secure link. Each link is cryptographically signed so it can't be forged, and only the first click on a claim is recorded, even if two decisions arrive at the same moment.

## Functional Requirements

### FR1: Create a signature (sign)
Create an HMAC-SHA256 signature of a payload string using a secret key, returned as 64 lowercase hexadecimal characters.

**How it will be tested:** `test_the_signature_is_hmac_sha256_in_hex()` checks the signature for a known input matches the expected hash, different inputs and keys produce different signatures, and all characters are hex digits.

### FR2: Create a signed token (make_token)
Assemble a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**How it will be tested:** `test_a_good_link_works()` checks the token has the right structure (four parts, correct claim_id and decision) and that `check_token()` accepts it.

### FR3: Validate a token (check_token)
Check a token's structure, signature, and expiry. Return a tuple `(outcome, claim_id, decision)` where:
- `outcome` is "ok" (valid and not expired), "invalid" (wrong structure or signature mismatch), or "expired" (valid structure but now >= expiry time)
- For "invalid", return empty strings for claim_id and decision
- For "expired" or "ok", return the actual claim_id and decision from the token
- Use `hmac.compare_digest()` to compare signatures (timing-safe, prevents attackers learning the signature by measuring comparison time)

**Structure rules:**
- Exactly four dot-separated parts
- Claim ID matches pattern `EXP-\d+`
- Decision is "approve" or "reject"
- Expiry is digits only
- Signature is exactly 64 lowercase hex characters

**How it will be tested:**
- `test_a_changed_letter_is_refused()`: changing any part (claim, decision, expiry, or signature) makes the token invalid
- `test_a_link_signed_with_another_key_is_refused()`: a token signed with a different key is invalid
- `test_a_badly_formed_token_is_refused()`: tokens with wrong structure (empty, wrong number of parts, bad decision, nonsense) are invalid
- `test_an_expired_link_is_refused()`: a token where now >= expiry returns "expired" with the claim_id and decision still populated

### FR4: Record the first decision (record_decision)
Update the claim's status to the manager's decision (approved or rejected), but only if the claim is still in `manager_review` status. Return True if this was the first click (the UPDATE changed a row), False otherwise (claim already decided or doesn't exist).

**Implementation:** Use one SQL UPDATE with a WHERE clause that includes both `claim_id = ?` AND `status = 'manager_review'`. The row count tells us if the UPDATE changed anything. This ensures two simultaneous clicks can't both succeed: whichever one the database processes first will change the status, and the second will find status no longer equals 'manager_review'.

**How it will be tested:**
- `test_the_first_click_records_the_decision()`: the first call returns True and updates the status and decided_by fields
- `test_a_second_click_changes_nothing()`: a second call with a different decision returns False and leaves the first decision unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()`: calling with a claim not in manager_review status returns False and changes nothing

## Guardrails

### G1: Links cannot be forged or altered
**What must never happen:** An attacker cannot create a valid approval link or modify an existing one (changing the claim ID, the decision, or the expiry) without knowing the secret key.

**How code enforces it:** The signature is HMAC-SHA256 over the payload. HMAC is a keyed hash: without the secret key, an attacker can't create a valid signature. If even one character in the payload changes, the signature won't match. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, which is timing-safe (it always takes the same time regardless of how many characters match, preventing timing attacks where an attacker measures response time to guess the signature byte by byte).

**Test coverage:** `test_a_changed_letter_is_refused()` verifies that changing any part of the token invalidates it. `test_a_link_signed_with_another_key_is_refused()` verifies that a token signed with a different key fails validation.

### G2: Only the first decision is recorded
**What must never happen:** If the manager clicks Approve and then Reject (or the same decision twice, or two different decisions at the same millisecond), the second click must not overwrite the first.

**How code enforces it:** `record_decision()` uses a single atomic UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause checks the current status is still 'manager_review'. The first click changes the status to 'approved' or 'rejected', so the second click's WHERE clause finds no matching row and changes nothing. The database's transaction isolation ensures this works even with simultaneous requests. The function doesn't commit; `approvals.py` manages the transaction and will roll back if anything fails.

**Test coverage:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice and verifies the second call returns False and the status remains what the first call set.

### G3: The secret key is never exposed
**What must never happen:** The secret key must never appear in logs, error messages, committed code, or any output.

**How code enforces it:** The key lives in `data/approval.key` (which is in `.gitignore`) and is loaded by `approvals.py`. Our functions in `links.py` receive it as a parameter and use it only for the HMAC operation. We never print, log, or return the key. The key never appears in any docstring, comment, or test fixture in `links.py`.

**Test coverage:** Manual review at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for API keys (the desk doesn't use them in this module, but it's the standard check). `git check-ignore data/approval.key` confirms the key file is ignored.

## Out of Scope

- Creating or displaying the manager's web pages (already done in `approval_pages.py`)
- Managing the secret key or link expiry (already done in `approvals.py`)
- Filing claims or running the automatic checks (earlier modules)
- Testing through the web interface (the success criteria use the terminal commands)
