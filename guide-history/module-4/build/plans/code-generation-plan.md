# Code Generation Plan - Module 4: decide_claim()

## Task: Implement decide_claim() in claim_rules.py

### Step 1: Parse the expense date
- [x] Parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] This ensures date comparison works correctly and cannot be fooled by string formatting

### Step 2: Build the duplicate-detection set
- [x] Create a helper function `_normalize_vendor(vendor: str) -> str` that strips whitespace, converts to uppercase, and collapses multiple spaces to single spaces using regex or `.split()` and `" ".join()`
- [x] Build a set comprehension from `earlier_claims`: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] This makes duplicate lookup O(1) instead of O(n)

### Step 3: Implement FIN-001 meal limit check
- [x] Get the meal limit for the employee's grade: `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If limit exists and `claim["amount"] <= limit`, the check passes
- [x] If limit is None (grade not found) or amount exceeds limit, the check fails
- [x] Build the check dictionary with `rule_id="FIN-001"`, `name="Meal limit for grade"`, `checked` describing the amount vs limit for the grade, and `passed` boolean

### Step 4: Implement FIN-003 deadline check
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if `age_days <= rules["max_age_days"]`
- [x] Build the check dictionary with `rule_id="FIN-003"`, `name="30-day deadline"`, `checked` describing the expense date age vs the limit, and `passed` boolean

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize the current claim's vendor using `_normalize_vendor(claim["vendor"])`
- [x] Build the lookup key: `(normalized_vendor, claim["expense_date"])`
- [x] Check if this key is in the earlier_claims set (if in set, it's a duplicate and fails)
- [x] Build the check dictionary with `rule_id="FIN-008"`, `name="Duplicate check"`, `checked` describing the vendor and date being checked, and `passed` boolean

### Step 6: Collect all three checks
- [x] Create a list `checks` containing the three check dictionaries in order: FIN-001, FIN-003, FIN-008
- [x] This ensures all checks run and appear in the result even if one fails

### Step 7: Determine the final decision
- [x] If the FIN-008 check failed (duplicate): set `decision="refused"`, `decided_by="FIN-008"`
- [x] Else if the FIN-003 check failed (deadline): set `decision="refused"`, `decided_by="FIN-003"`
- [x] Else if all three checks passed: set `decision="approved"`, `decided_by="AUTO-001"`
- [x] Otherwise (FIN-001 failed): set `decision="manager_review"`, `decided_by=""`

### Step 8: Return the result
- [x] Return a dictionary with keys `decision`, `decided_by`, and `checks`

### Step 9: Run tests
- [x] Run `uv run pytest tests/test_module4.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all earlier tests still pass
- [x] Run the end-to-end check with RC-14
- [x] Run `uv run check.py` and verify all lines pass

### Step 10: Review and document
- [x] Add inline comments explaining the normalization logic and the decision precedence (duplicate > deadline > manager_review > approved)
