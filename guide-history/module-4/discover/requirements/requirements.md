# Requirements - Module 4: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent for manager review using three finance rules. The function must be pure Python with no external dependencies (no AI, files, database, or clock), making it easy to test and impossible to fool.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rules dictionary. A claim at or under the limit passes. A claim over the limit fails and routes to manager review. If the employee's grade is empty or not found in the meal limits, the check fails (we cannot approve what we don't have a limit for).

**Test:** Claims at the limit pass (`test_exactly_at_the_meal_limit_passes`). Claims one rupee over go to manager review (`test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`). Unknown grades go to manager review (`test_no_known_limit_for_the_grade_goes_to_the_manager`).

### FR-2: Check 30-day deadline (FIN-003)
The function checks that the expense date is at most `max_age_days` (30) calendar days old, calculated as `(today - expense_date).days <= 30`. The expense_date arrives as a string "YYYY-MM-DD" and must be parsed to a `datetime.date` object. A claim 30 days old passes; 31 days old is refused with `decided_by="FIN-003"`.

**Test:** 30 days old passes (`test_thirty_days_old_passes`). 31 days old is refused (`test_thirty_one_days_old_is_refused_by_fin_003`).

### FR-3: Detect duplicates (FIN-008)
The function checks whether the employee has already filed a claim with the same vendor and expense date. Vendor matching ignores case and extra spaces: "Cafe  Aroma " matches "CAFE AROMA". The function builds a set of normalized `(vendor, date)` pairs once from `earlier_claims`, so each lookup is O(1). A duplicate is refused with `decided_by="FIN-008"`.

**Test:** Same vendor and date is a duplicate (`test_a_duplicate_is_refused_by_fin_008`). Same vendor on a different date is not a duplicate (`test_same_vendor_on_another_day_is_not_a_duplicate`).

### FR-4: Run all three checks in order
All three checks run and appear in the result in the order FIN-001, FIN-003, FIN-008, even when an earlier check fails. This gives full visibility into the decision for transparency and debugging.

**Test:** Passing claims return all three checks (`test_a_claim_that_passes_all_three_rules_is_approved`).

### FR-5: Determine final decision
The function returns a decision: "refused" if FIN-003 or FIN-008 fails, "approved" only if all three rules pass, or "manager_review" for anything else (over the limit, unknown grade, or any other unclear case). When both deadline and duplicate fail, duplicate wins: `decided_by="FIN-008"`. Approval sets `decided_by="AUTO-001"`. Manager review sets `decided_by=""`.

**Test:** All pass returns approved (`test_a_claim_that_passes_all_three_rules_is_approved`). Duplicate wins over deadline (`test_a_duplicate_wins_over_the_deadline`).

### FR-6: Return detailed check information
Each check in the `checks` list includes `rule_id` (like "FIN-001"), `name` (human-readable like "Meal limit for grade"), `checked` (a string showing what was compared, like "₹1200 against limit ₹2500 for grade 3"), and `passed` (boolean).

**Test:** Each check has these fields (`test_each_check_says_what_was_compared`).

## Guardrails

**G-1: Pure function (no side effects):** `decide_claim()` does not call any AI model, read files, query a database, or check the clock. All inputs arrive as arguments. This isolation means the function cannot be fooled by malicious receipt text, cannot leak data, and can be tested instantly without setup.

**How enforced:** The function signature takes all inputs as parameters (`claim`, `rules`, `earlier_claims`, `today`). The tests pass no API keys and run in milliseconds, proving no external calls are made.

**G-2: Conservative approval (anything unclear routes to review):** The function approves only when all three rules clearly pass. Unknown grades, missing limits, amounts over the limit, or any ambiguity routes to manager review, never to approval. This "fail closed" approach protects the company from incorrect automatic approvals.

**How enforced:** Code checks for missing grade in the meal_limit dictionary and routes to manager review. Test `test_no_known_limit_for_the_grade_goes_to_the_manager` verifies this.

**G-3: Duplicate detection cannot be bypassed:** Duplicate matching normalizes vendor names (uppercase, stripped, spaces collapsed) so variations like "Cafe Aroma", "CAFE  AROMA", and "cafe aroma " all match. Using a prebuilt set makes the check fast and impossible to defeat with spacing or case tricks.

**How enforced:** Vendor normalization uses `.strip().upper()` and space collapsing. Test `test_a_duplicate_is_refused_by_fin_008` verifies that "CAFE AROMA" matches "Cafe  Aroma ".

**G-4: Date comparison uses date objects, not strings:** Parsing the expense date to `datetime.date` and comparing date objects ensures the 30-day check is accurate and cannot be confused by text formatting.

**How enforced:** Code parses `claim["expense_date"]` with `datetime.date.fromisoformat()` and compares with the `today` date object. Tests pass date strings and expect exact day counts.

## Summary

This module implements `decide_claim()`, the function that applies three finance rules (meal limit, deadline, duplicate) to decide a claim. By keeping the function pure and isolated from AI and external systems, we ensure it cannot be manipulated by malicious input. The function enforces conservative approval (anything unclear goes to review), runs all checks for transparency, and returns detailed information for auditing.
