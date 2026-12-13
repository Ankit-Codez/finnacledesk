"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date from string to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build duplicate-detection set with normalized vendors
    def _normalize_vendor(vendor: str) -> str:
        """Normalize vendor: strip, uppercase, collapse multiple spaces to one."""
        return " ".join(vendor.strip().upper().split())
    
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 3: FIN-001 meal limit check
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is not None and amount <= limit:
        fin001_passed = True
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    elif limit is None:
        fin001_passed = False
        fin001_checked = f"grade {grade!r}: no limit known" if grade else "grade unknown or empty: no limit known"
    else:
        fin001_passed = False
        fin001_checked = f"₹{amount:,.2f} exceeds limit ₹{limit:,.2f} for grade {grade}"
    
    fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: FIN-003 deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    fin003 = {
        "rule_id": "FIN-003",
        "name": "30-day deadline",
        "checked": f"expense date {claim['expense_date']} is {age_days} days old (limit: {max_age} days)",
        "passed": fin003_passed
    }
    
    # Step 5: FIN-008 duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    duplicate_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = duplicate_key not in earlier_set
    
    fin008 = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": f"vendor {claim['vendor']!r} on {claim['expense_date']}",
        "passed": fin008_passed
    }
    
    # Step 6: Collect all three checks in order
    checks = [fin001, fin003, fin008]
    
    # Step 7: Determine the final decision (duplicate > deadline > manager_review > approved)
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return the result
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
