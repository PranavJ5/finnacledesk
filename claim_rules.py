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
    # Step 1: Helper function to normalize vendor names
    def _normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: lowercase and collapse multiple spaces to single spaces."""
        return " ".join(vendor.split()).lower()
    
    # Step 2: Parse the expense date string to a date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 3: Build the duplicate detection set
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 4: Initialize checks list
    checks = []
    
    # Step 5: FIN-001 - Meal limit check
    grade = claim.get("grade", "")
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is not None:
        fin001_passed = amount <= limit
        checked_msg = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        checked_msg = f"₹{amount:,.2f}, but no limit found for grade '{grade}'"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # Step 6: FIN-003 - Deadline check (30 days)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within 30 days",
        "checked": f"{age_days} days old, limit is {max_age} days",
        "passed": fin003_passed
    })
    
    # Step 7: FIN-008 - Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": fin008_passed
    })
    
    # Step 8: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate takes priority
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All checks pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed (over limit or no limit for grade)
        decision = "manager_review"
        decided_by = ""
    
    # Step 9: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
