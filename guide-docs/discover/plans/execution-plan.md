# Execution Plan - Module 4: decide_claim()

## Files to change

### claim_rules.py (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only application file that changes in this module.

## Implementation order

### Step 1: Parse and normalize inputs
- Parse the expense_date string to a `datetime.date` object using `date.fromisoformat(claim["expense_date"])`
- Build the duplicate-detection set once from `earlier_claims`: normalize each vendor with `.strip().upper()` and collapse multiple spaces to single spaces, pair with the expense_date, store in a set

### Step 2: Implement the three checks
- **FIN-001 Meal limit:** Check if the grade exists in `rules["meal_limit"]`. If yes, compare `claim["amount"] <= limit`. If no (grade missing or not in dict), the check fails.
- **FIN-003 Deadline:** Calculate age as `(today - expense_date).days`, check if `age <= rules["max_age_days"]`
- **FIN-008 Duplicate:** Normalize the claim's vendor the same way, build `(normalized_vendor, expense_date)`, check if it's in the duplicate set

Build a list of three check dictionaries, each with `rule_id`, `name`, `checked` (description of what was compared), and `passed` (boolean).

### Step 3: Determine the final decision
- If FIN-008 failed (duplicate): return `decision="refused"`, `decided_by="FIN-008"`
- Else if FIN-003 failed (deadline): return `decision="refused"`, `decided_by="FIN-003"`
- Else if all three passed: return `decision="approved"`, `decided_by="AUTO-001"`
- Otherwise (FIN-001 failed or any other unclear case): return `decision="manager_review"`, `decided_by=""`

Return the dictionary with `decision`, `decided_by`, and `checks`.

## Tests to run

1. **Module 4 tests:** `uv run pytest tests/test_module4.py` - must pass all tests
2. **All tests:** `uv run pytest` - must pass all earlier modules' tests too
3. **End-to-end check:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` - must show "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` - must pass every line

## What we will not do

- Change any given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`)
- Add logging, file writes, or database calls inside `decide_claim()` - it stays pure
- Add extra validations beyond the three rules - `claim_decision.py` already adds the desk's guardrails
- Create helper functions unless they meaningfully simplify the code (vendor normalization might warrant one, but we'll see during implementation)
