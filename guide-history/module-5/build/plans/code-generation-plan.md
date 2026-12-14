# Code Generation Plan - Module 5

## Steps

### Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] Replace the `NotImplementedError` in `sign()` with implementation
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest: `hmac_obj.hexdigest()`
- [x] Verify with test: Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex`

### Step 2: Implement `make_token()` function
- [x] Replace the `NotImplementedError` in `make_token()` with implementation
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the payload and key to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`
- [x] Verify with test: Run `uv run pytest tests/test_module5.py::test_a_good_link_works`

### Step 3: Implement `check_token()` function
- [x] Import `re` module at the top of `links.py`
- [x] Replace the `NotImplementedError` in `check_token()` with implementation
- [x] Handle None/empty token: if not token or token empty after strip, return `("invalid", "", "")`
- [x] Strip the token and split by dot: `parts = token.strip().split(".")`
- [x] Check for exactly 4 parts: if not 4 parts, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches `EXP-\d+` pattern using regex: `re.fullmatch(r'EXP-\d+', claim_id)`
- [x] Validate decision is "approve" or "reject": `decision in ("approve", "reject")`
- [x] Validate expiry_str is 1-12 digits: `re.fullmatch(r'\d{1,12}', expiry_str)`
- [x] Validate signature is exactly 64 hex characters: `re.fullmatch(r'[0-9a-f]{64}', signature)`
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Compute expected signature: `expected = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures with `hmac.compare_digest(signature, expected)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry to int and check against now: `if now >= int(expiry_str):`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`
- [x] Verify with tests: Run all check_token tests (changed letter, wrong key, bad form, expired)

### Step 4: Implement `record_decision()` function
- [x] Replace the `NotImplementedError` in `record_decision()` with implementation
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return True if rowcount == 1, else False: `return rowcount == 1`
- [x] Verify with tests: Run all record_decision tests (first click, second click, not waiting)

### Step 5: Run all Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v` to verify all tests pass
- [x] Check the output for all tests marked as PASSED

### Step 6: Run all project tests
- [x] Run `uv run pytest` to ensure earlier modules' tests still pass
- [x] Verify no regressions

### Step 7: Test with approvals.py commands
- [x] Run `uv run approvals.py list` to see waiting claims
- [x] If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

### Step 8: Run code quality check
- [x] Run `uv run check.py` to verify all quality checks pass
- [x] Fix any issues reported

### Step 9: Verify no secrets in code
- [x] Review `links.py` to ensure no print/log statements with the key
- [x] Confirm no hardcoded keys or sensitive values

## Implementation Notes

- **HMAC usage:** Use `hmac.compare_digest()` only for signature comparison (constant-time), not for other string comparisons
- **Regex patterns:** Use `re.fullmatch()` to ensure entire string matches, not just a substring
- **Transaction handling:** `record_decision()` does not call `conn.commit()` - the caller manages this
- **Error handling:** Let database exceptions propagate; don't catch them in `record_decision()`
- **Token format:** Strictly follow the format claim_id.decision.expiry.signature with exactly three dots
