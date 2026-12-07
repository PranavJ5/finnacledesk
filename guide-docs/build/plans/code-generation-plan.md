# Code Generation Plan — Module 5

## Implementation steps

- [x] **Step 1:** Add imports at the top of `links.py`
  - Import `hmac` for HMAC-SHA256 operations
  - Import `hashlib` for SHA256 hash algorithm
  - Import `re` for regular expression pattern matching (claim ID validation)

- [x] **Step 2:** Implement `sign(payload: str, key: bytes) -> str`
  - Encode the payload string to UTF-8 bytes
  - Create HMAC with `hmac.new(key, payload_bytes, hashlib.sha256)`
  - Return the hexadecimal digest (64 lowercase hex characters)

- [x] **Step 3:** Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get the signature
  - Return `f"{payload}.{signature}"` (four dot-separated parts)

- [x] **Step 4:** Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
  - Split token by dots: `parts = token.split(".")`
  - Check structure: exactly 4 parts, return `("invalid", "", "")` if not
  - Extract: `claim_id = parts[0]`, `decision = parts[1]`, `expiry_str = parts[2]`, `signature = parts[3]`
  - Validate claim_id: matches pattern `^EXP-\d+$`, return `("invalid", "", "")` if not
  - Validate decision: is "approve" or "reject", return `("invalid", "", "")` if not
  - Validate expiry_str: all digits using `.isdigit()`, return `("invalid", "", "")` if not
  - Validate signature: exactly 64 characters and all are hex digits (0-9a-f), return `("invalid", "", "")` if not
  - Reconstruct payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
  - Recompute expected signature: `expected = sign(payload, key)`
  - Compare signatures using `hmac.compare_digest(signature, expected)`, return `("invalid", "", "")` if False
  - Check expiry: `if now >= int(expiry_str): return ("expired", claim_id, decision)`
  - Return `("ok", claim_id, decision)` if all checks pass

- [x] **Step 5:** Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - Execute guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
  - Check row count: `first = cursor.rowcount == 1`
  - Return `first` (True if one row updated, False otherwise)
  - Do NOT call `conn.commit()`

- [x] **Step 6:** Run `uv run pytest tests/test_module5.py -v` and verify all tests pass

- [x] **Step 7:** Run `uv run pytest` and verify all earlier tests still pass

- [x] **Step 8:** Run `uv run check.py` and verify all checks pass

## Notes

- The signature comparison in Step 4 uses `hmac.compare_digest()` to prevent timing attacks (as required by the checklist and rules)
- The UPDATE in Step 5 is guarded by the WHERE clause including `status = 'manager_review'`, ensuring only the first click records (as required by the checklist)
- Step 5 does not commit, leaving transaction control to the caller (as required by the checklist)
