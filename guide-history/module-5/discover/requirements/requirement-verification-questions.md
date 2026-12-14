# Requirements Verification Questions - Module 5

## Question 1: Token structure validation
When `check_token()` validates the token structure, should it accept claim IDs with any prefix (like "RC-10" from the context), or only "EXP-" prefixed IDs as shown in the docstring and tests?

A. Only "EXP-" prefixed claim IDs (match the pattern `EXP-\d+`)
B. Any claim ID that exists in the database
C. Both "EXP-" and "RC-" prefixed claim IDs
D. Other (please describe)

**Recommended:** A - The docstring and tests explicitly show `EXP-\d+` as the pattern, and the given code uses this pattern in `approvals.py` (TOKEN_PATTERN).

[Answer]:A

---

## Question 2: Signature encoding
The `sign()` function must return 64 lowercase hexadecimal characters. Should we use standard `hexdigest()` from the HMAC object, or do we need any special encoding?

A. Use `hmac.new().hexdigest()` directly (already returns lowercase hex)
B. Use `hmac.new().digest()` and manually convert to hex
C. Use `.hex()` method on the digest bytes
D. Other (please describe)

**Recommended:** A - The `hexdigest()` method is the standard way to get the hex representation and returns lowercase by default.

[Answer]:A

---

## Question 3: Token expiry boundary condition
When checking if a link has expired, should the expiry timestamp itself be considered expired (now >= expiry) or still valid (now > expiry)?

A. Expired at the exact expiry timestamp (now >= expiry, as shown in test_an_expired_link_is_refused)
B. Valid at the exact expiry timestamp (now > expiry)
C. Other (please describe)

**Recommended:** A - The test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning NOW >= expiry counts as expired.

[Answer]:A

---

## Question 4: Empty or whitespace tokens
How should `check_token()` handle empty strings, None, or whitespace-only tokens?

A. Return ("invalid", "", "") for all these cases
B. Strip whitespace first, then validate
C. Raise an exception
D. Other (please describe)

**Recommended:** A - The test includes `""` in the badly-formed tokens that should return ("invalid", "", ""). The approvals.py code strips tokens before passing them, but check_token should still be defensive.

[Answer]:A

---

## Question 5: Database transaction handling in record_decision()
The function must not commit, as approvals.py manages the transaction. Should `record_decision()` catch any database exceptions, or let them propagate?

A. Let all exceptions propagate; the caller handles rollback
B. Catch exceptions and return False
C. Catch exceptions and re-raise after logging
D. Other (please describe)

**Recommended:** A - The given code in `approvals.py` has a try-except-finally block that handles rollback. The function should focus only on the UPDATE logic.

[Answer]:A

---

## Question 6: Signature comparison in check_token()
The rules require using `hmac.compare_digest()` for constant-time comparison. Where exactly should this be applied?

A. When comparing the signature from the token with the computed signature for the payload
B. When comparing any two strings in the validation process
C. For both signature comparison and decision string comparison
D. Other (please describe)

**Recommended:** A - Only the signature comparison needs timing-attack protection. Other validations (decision == "approve", claim ID pattern matching) don't need constant-time comparison.

[Answer]:A

---

## Assumptions

1. **Token format:** The token structure is strictly `claim_id.decision.expiry.signature` with exactly three dots, as documented in the docstring and enforced by the TOKEN_PATTERN in approvals.py.

2. **Valid decisions:** Only "approve" and "reject" are valid decision values, as shown in the DECISIONS dict in approvals.py.

3. **Claim ID pattern:** Claim IDs must match `EXP-\d+` based on the docstring examples and TOKEN_PATTERN regex.

4. **Signature length:** The signature must be exactly 64 characters (32 bytes in hex), as this is the output length of HMAC-SHA256.

5. **Expiry format:** The expiry is an integer timestamp (seconds since Unix epoch) represented as a string of 1-12 digits, based on TOKEN_PATTERN.

6. **UTF-8 encoding:** When computing the HMAC, the payload string should be encoded as UTF-8, as this is Python's standard and what the sign() docstring specifies.

7. **Status field:** The claims table has a "status" column that can be "manager_review", "approved", "rejected", etc., and a "decided_by" column that should be set to "manager" when the manager decides.

8. **Atomicity:** The guarded UPDATE in record_decision() must be atomic; SQLite guarantees this within a transaction that the caller manages.
