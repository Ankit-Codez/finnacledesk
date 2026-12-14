# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()` - implement HMAC-SHA256 signature generation
- `make_token()` - build the token string
- `check_token()` - validate token structure, signature, and expiry
- `record_decision()` - atomic UPDATE with guarded WHERE clause

This is the only file that will be modified.

## Implementation Order

### Step 1: Implement `sign()` function
Create the HMAC-SHA256 signature using Python's `hmac` and `hashlib` modules:
- Take payload string and key bytes as inputs
- Encode payload as UTF-8
- Compute HMAC-SHA256 with the key
- Return as 64 lowercase hexadecimal characters using `hexdigest()`

### Step 2: Implement `make_token()` function
Build the token string in the required format:
- Join claim_id, decision, and expires_at with dots: "claim_id.decision.expires_at"
- Call `sign()` on this payload with the key
- Append the signature with another dot: "claim_id.decision.expires_at.signature"
- Return the complete token

### Step 3: Implement `check_token()` function
Validate the token through multiple checks:
- Handle empty/None tokens: return ("invalid", "", "")
- Split token by dots; verify exactly 4 parts
- Validate claim_id matches pattern `EXP-\d+` (regex check)
- Validate decision is "approve" or "reject"
- Validate expiry is 1-12 digits
- Validate signature is exactly 64 hexadecimal characters
- Recompute signature for the first three parts using `sign()`
- Compare signatures with `hmac.compare_digest()` for constant-time comparison
- Check expiry: if now >= expiry, return ("expired", claim_id, decision)
- Return ("ok", claim_id, decision) if all checks pass
- Return ("invalid", "", "") for any validation failure

### Step 4: Implement `record_decision()` function
Update the claim status atomically:
- Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Get the row count from the cursor
- Return True if rowcount == 1 (this was the first click)
- Return False if rowcount == 0 (already decided or not waiting)
- Do not commit (caller manages transaction)

## Tests to Write

No new test files will be written. The locked tests in `tests/test_module5.py` will verify all functionality.

## Tests to Run

1. `uv run pytest tests/test_module5.py` - verify all Module 5 tests pass
2. `uv run pytest` - verify all earlier module tests still pass
3. `uv run approvals.py list` - verify a waiting claim shows with links
4. `uv run approvals.py decide "<approve_link>"` - verify decision is recorded and idempotent
5. `uv run check.py` - verify code quality

## What We Will Not Do

- **No changes to given files:** `approvals.py`, `approval_pages.py`, `tests/test_module5.py` remain unchanged
- **No web UI changes:** The pages already exist and work
- **No database schema changes:** The claims table structure is already correct
- **No key generation code:** `approvals.py` already handles key creation and storage
- **No logging or debugging code:** Keep functions pure; no print/log statements
- **No extra abstractions:** Implement exactly what the docstrings specify
- **No additional features:** Focus only on the four required functions

## Unit of Work

This is one focused unit of work: implementing four interdependent functions that together provide signed approval links with first-click-wins semantics. The functions are tested together because they form a complete security feature.

Expected implementation time: approximately 30-45 minutes for coding and testing.
