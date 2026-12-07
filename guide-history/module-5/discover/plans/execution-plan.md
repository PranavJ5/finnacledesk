# Execution Plan — Module 5

## Files to change

### links.py
Fill in the four empty functions:

1. **sign(payload: str, key: bytes) -> str**
   - Import `hmac` and `hashlib` at the top of the file
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
   - Return `.hexdigest()` (lowercase hex)

2. **make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str**
   - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign(payload, key)` to get the signature
   - Return `f"{payload}.{signature}"`

3. **check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]**
   - Split the token by dots and check it has exactly 4 parts
   - Validate each part's format (claim ID pattern, decision in {"approve", "reject"}, expiry is digits, signature is 64 hex chars)
   - If any validation fails, return `("invalid", "", "")`
   - Reconstruct the payload from the first three parts and recompute the signature using `sign()`
   - Use `hmac.compare_digest()` to compare the recomputed signature with the token's signature
   - If signatures don't match, return `("invalid", "", "")`
   - Check if `now >= int(expires_at)`: if so, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool**
   - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use `cursor.rowcount` to check if a row was updated
   - Return `True` if rowcount is 1 (first click), `False` if 0 (already decided or not found)
   - Don't call `conn.commit()`; the caller manages the transaction

## Order of implementation

1. **sign()** — simplest function, used by the others
2. **make_token()** — uses sign(), straightforward assembly
3. **check_token()** — most complex, validates structure and uses sign() to verify
4. **record_decision()** — independent of the token functions, database operation

## Tests to run

After implementing all four functions:

1. `uv run pytest tests/test_module5.py -v` — the locked tests for this module
2. `uv run pytest` — ensure earlier modules' tests still pass
3. `uv run approvals.py list` — see a waiting claim with links (file RC-10 as E013 if none exist)
4. `uv run approvals.py decide "<approve_link>"` — record a decision, then run again to verify second click does nothing
5. `uv run check.py` — lint and style checks

## What we will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add validation for the secret key length (the given code creates 32-byte keys; our functions accept any length)
- Add logging or error messages inside the four functions (they return values that the caller interprets)
- Test through the web interface (the terminal commands and pytest are sufficient)
