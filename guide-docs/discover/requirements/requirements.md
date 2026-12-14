# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Fill in four functions in `links.py` that make manager approval links unforgeable and ensure only the first decision is recorded, even if two clicks arrive simultaneously.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
The `sign(payload, key)` function creates a signature for any string payload using HMAC-SHA256 with the given secret key. The signature is returned as exactly 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature for a known input matches the expected hash, and that different payloads or keys produce different signatures.

### FR2: Make a signed token
The `make_token(claim_id, decision, expires_at, key)` function creates a token in the exact format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` verifies the token starts with the claim ID and decision, has exactly three dots, and passes validation.

### FR3: Validate a token's structure, signature, and expiry
The `check_token(token, key, now)` function validates a token and returns `(outcome, claim_id, decision)`:
- **outcome = "ok"**: token is well-formed, signature matches, and not expired
- **outcome = "invalid"**: wrong structure (claim ID not EXP-\d+, decision not approve/reject, expiry not 1-12 digits, signature not 64 hex chars), signature doesn't match, or empty/None token
- **outcome = "expired"**: valid token but now >= expiry timestamp

For "invalid", claim_id and decision are empty strings. Signatures are compared with `hmac.compare_digest()` for constant-time comparison.

**Tests:**
- `test_a_changed_letter_is_refused()` - any character change makes token invalid
- `test_a_link_signed_with_another_key_is_refused()` - wrong key produces invalid
- `test_a_badly_formed_token_is_refused()` - malformed tokens return invalid
- `test_an_expired_link_is_refused()` - expired tokens identified correctly

### FR4: Record the manager's decision exactly once
The `record_decision(conn, claim_id, new_status)` function updates the claim's status to new_status (approved or rejected) and sets decided_by to 'manager', but only if the claim's status is still 'manager_review'. Returns True if this click was first (a row was updated), False otherwise.

This is implemented as one atomic UPDATE with a WHERE clause that checks both claim_id and status = 'manager_review'. The row count tells whether the update succeeded. The function does not commit; the caller manages the transaction.

**Tests:**
- `test_the_first_click_records_the_decision()` - first call updates status and decided_by
- `test_a_second_click_changes_nothing()` - second call with different status returns False and doesn't change the row
- `test_a_claim_that_is_not_waiting_is_never_changed()` - claims not in manager_review status are never updated

## Guardrails

### G1: Links cannot be forged
**Threat:** An attacker tries to approve a claim by crafting a fake token or modifying an existing one.

**Protection:** Every token includes an HMAC-SHA256 signature computed over claim_id.decision.expiry using a secret key that only the server knows (stored in data/approval.key with owner-only permissions). Changing even one character breaks the signature, which is verified with `hmac.compare_digest()` to prevent timing attacks that could reveal information about valid signatures.

**Enforcement:** `check_token()` recalculates the signature and returns "invalid" if it doesn't match. The signature comparison uses constant-time comparison to prevent timing side channels.

**Test:** `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` verify that any tampering is detected.

### G2: Only the first decision counts
**Threat:** A manager clicks Approve and Reject at nearly the same time, or clicks twice, potentially creating a race condition where both succeed or the second overwrites the first.

**Protection:** The decision is recorded with one guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Only if status is still 'manager_review' does the update succeed. No separate read-then-write, which could allow both transactions to pass their read checks.

**Enforcement:** `record_decision()` returns True only if the UPDATE changed a row (rowcount = 1). The caller (approvals.py) commits only on True, otherwise rolls back. A second click finds status already changed and returns False.

**Test:** `test_a_second_click_changes_nothing()` verifies that after one decision is recorded, another call returns False and leaves the status unchanged.

### G3: Secrets never leak
**Threat:** The secret signing key appears in logs, error messages, test output, or committed files, allowing attackers to forge links.

**Protection:** The key is stored in data/approval.key with owner-only permissions (0600), and that file is in .gitignore. The key is loaded only by `approvals.py` and passed as bytes to the functions. No function prints, logs, or commits the key. The finish checklist includes a grep check on staged files for common API key patterns.

**Enforcement:** Code never includes print/log statements with the key. The git pre-commit check (run at Finish) ensures data/approval.key is never staged.

**Test:** Manual verification at Finish stage that `git check-ignore data/approval.key` confirms it's ignored, and the key grep finds nothing in staged files.
