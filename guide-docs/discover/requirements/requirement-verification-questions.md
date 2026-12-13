# Requirements Verification Questions - Module 4

## Question 1: Check order and precedence
When a claim fails multiple rules (for example, it's both a duplicate and past the deadline), which rule's refusal should `decide_claim()` report in `decided_by`?

**Options:**
- A. FIN-008 (duplicate) always wins if present
- B. FIN-003 (deadline) wins over FIN-008
- C. The first failed rule in the order FIN-001, FIN-003, FIN-008
- D. Other (please describe)

**Recommended:** A. FIN-008 (duplicate) always wins if present

**Why:** The test `test_a_duplicate_wins_over_the_deadline` expects `decided_by` to be "FIN-008" when both rules fail. Duplicate detection should run and refuse first, because a duplicate claim should never reach further processing regardless of its other properties.

[Answer]:A

---

## Question 2: Vendor normalization for duplicate detection
How should vendor names be normalized when building the duplicate-detection set?

**Options:**
- A. Convert to uppercase and collapse multiple spaces to one space, keeping leading/trailing spaces
- B. Convert to uppercase, strip leading/trailing spaces, and collapse internal multiple spaces to one
- C. Convert to lowercase and strip all spaces
- D. Other (please describe)

**Recommended:** B. Convert to uppercase, strip leading/trailing spaces, and collapse internal multiple spaces to one

**Why:** The test shows "CAFE AROMA" matching "Cafe  Aroma " (note the extra internal space and trailing space). The simplest approach is `.strip().upper()` with space collapsing, which handles both case-insensitivity and extra spacing without being overly aggressive.

[Answer]:B

---

## Question 3: Date comparison for the deadline check
The docstring says "30 days passes, 31 fails." Does this mean the age is calculated as `(today - expense_date).days`, and we check `age <= 30`?

**Options:**
- A. Yes, `(today - expense_date).days <= 30`
- B. No, we should use `age < 30` (strictly less than)
- C. The age should be calculated differently (please describe)
- D. Other (please describe)

**Recommended:** A. Yes, `(today - expense_date).days <= 30`

**Why:** The test with `TODAY = date(2026, 12, 9)` expects `expense_date="2026-11-09"` (exactly 30 days before) to pass, and `expense_date="2026-11-08"` (31 days before) to fail. This matches `age <= max_age_days`.

[Answer]:A

---

## Question 4: Manager review condition for FIN-001
When should a claim go to manager review for the meal limit rule?

**Options:**
- A. Only when the amount exceeds the limit
- B. When the amount exceeds the limit OR when no limit exists for the employee's grade
- C. When the amount exceeds the limit OR the grade is empty string OR the grade is not in the meal_limit dictionary
- D. Other (please describe)

**Recommended:** C. When the amount exceeds the limit OR the grade is empty string OR the grade is not in the meal_limit dictionary

**Why:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` checks `grade=""` and expects manager review. The docstring says "anything not clearly fine goes to a person." If we don't have a limit for a grade, we can't approve it automatically.

[Answer]:C

---

## Question 5: Return structure details
Each check in the `checks` list must include `rule_id`, `name`, `checked`, and `passed`. Should `name` be a human-readable description of the rule?

**Options:**
- A. Yes, like "Meal limit for grade", "30-day deadline", "Duplicate check"
- B. No, it should match the rule_id exactly
- C. It should be pulled from another data source
- D. Other (please describe)

**Recommended:** A. Yes, like "Meal limit for grade", "30-day deadline", "Duplicate check"

**Why:** The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is truthy, and `passed` is boolean. A descriptive name helps anyone reading the decision understand what was checked. The `checked` field holds what was actually compared (like "₹2600 against limit ₹2500").

[Answer]:A

---

## Question 6: Order of checks in the returned list
Should the three checks always appear in the order FIN-001, FIN-003, FIN-008 in the `checks` list, even if an earlier rule caused a refusal?

**Options:**
- A. Yes, all three checks should always run and appear in that order
- B. No, stop after the first failed check and only return checks up to that point
- C. Run all checks but put the failed one first
- D. Other (please describe)

**Recommended:** A. Yes, all three checks should always run and appear in that order

**Why:** The test `test_a_claim_that_passes_all_three_rules_is_approved` checks that the rule_id list is exactly `["FIN-001", "FIN-003", "FIN-008"]` and that all passed. This suggests all three checks should always be performed and reported, giving full visibility into the decision even when one fails. This is good practice for transparency and debugging.

[Answer]:A

---

## Assumptions

1. **Date parsing:** The `expense_date` arrives as a string in "YYYY-MM-DD" format and must be parsed to a `datetime.date` object for comparison with `today`.

2. **Amount type:** The `amount` in the claim dictionary is already a number (int or float), not a string, so no parsing is needed.

3. **Empty earlier_claims:** If `earlier_claims` is an empty list, the duplicate check should pass (no duplicates exist).

4. **Vendor field:** Both the current claim and earlier claims have a `vendor` field as a string.

5. **Grade lookup:** If the grade is not in `rules["meal_limit"]` or is an empty string, we cannot determine a valid limit, so the check fails and the claim goes to manager review.

6. **Check details format:** The `checked` field should be a human-readable string showing what was compared, like "₹1200 against limit ₹2500 for grade 3" or "2026-12-07 is 2 days old (limit: 30 days)".
