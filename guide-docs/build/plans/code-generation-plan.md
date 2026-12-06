# Module 3a: Code Generation Plan

## Step 1: Import csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` with the other imports

**Why:** We need Python's csv module to read `data/expense_claims.csv`. It's in the standard library, so no new dependency.

---

## Step 2: Define the empty input model
- [x] Create a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body, just `pass`)

**Why:** This enforces that the tool accepts no arguments. The test `test_the_tool_takes_no_inputs` checks the input schema has no properties.

**Example pattern from requirements:**
```python
class GetMyExpenseClaimsInput(BaseModel):
    """Input model that accepts no fields."""
    pass
```

---

## Step 3: Write the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring describing what it returns, the 8 fields, their formats, and that it takes no input

**Why:** The docstring is what the AI model sees. It needs to know:
- The tool retrieves the calling employee's expense claims
- No input required (the model doesn't specify whose claims)
- Each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees, as integer), status, submitted_on (YYYY-MM-DD)
- Returns newest first (by submission date)

**Pattern from search_handbook:**
```python
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the calling employee's expense claims,
    sorted newest first by submission date. Each claim has: claim_id (string),
    employee_id (string), expense_date (YYYY-MM-DD), vendor (string),
    category (string), amount (integer, in rupees), status (string),
    submitted_on (YYYY-MM-DD).
    """
```

---

## Step 4: Read and validate the asker
- [x] Get asker_id using `asker_id_from(ctx)` (the helper function already defined)
- [x] If asker_id is None, raise `ValueError("No asker in request context")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Guardrail G2—if there's no asker, fail securely. The test `test_a_call_with_no_asker_is_refused` expects an error mentioning "asker".

---

## Step 5: Read the CSV file
- [x] Open `data/expense_claims.csv` with UTF-8 encoding
- [x] Use `csv.DictReader` to read it as dictionaries
- [x] Convert the reader to a list so we can work with it

**Why:** DictReader gives us each row as a dict with column names as keys, which makes filtering easy.

**Pattern:**
```python
with open("data/expense_claims.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    all_claims = list(reader)
```

---

## Step 6: Filter claims by employee
- [x] Use a list comprehension to keep only claims where `claim["employee_id"] == asker_id`
- [x] Store in `my_claims`

**Why:** FR4—an employee sees only their own claims. String comparison is exact and case-sensitive.

---

## Step 7: Sort claims newest first
- [x] Sort `my_claims` by the `submitted_on` field in descending order
- [x] Use `sorted()` with a lambda key and `reverse=True`

**Why:** FR5—the test expects E012's claims as [EXP-0031, EXP-0027], which is sorted by submitted_on descending.

**Pattern:**
```python
my_claims = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)
```

---

## Step 8: Transform each claim
- [x] For each claim, create a new dict with only the 8 fields we want
- [x] Convert `amount` from string to int
- [x] Exclude `decided_by`
- [x] Keep dates as strings in YYYY-MM-DD format (unchanged from CSV)

**Why:** FR6—return exactly 8 fields, with amount as a number. The test `test_each_claim_has_the_described_fields` checks all 8 are present.

**Pattern:**
```python
result = []
for claim in my_claims:
    result.append({
        "claim_id": claim["claim_id"],
        "employee_id": claim["employee_id"],
        "expense_date": claim["expense_date"],
        "vendor": claim["vendor"],
        "category": claim["category"],
        "amount": int(claim["amount"]),
        "status": claim["status"],
        "submitted_on": claim["submitted_on"]
    })
```

---

## Step 9: Return as JSON
- [x] Use `json.dumps(result, ensure_ascii=False)` to convert the list to a JSON string
- [x] Return the string

**Why:** MCP tools return strings. The desk's `call_tool()` function in `mcp_runtime.py` parses it back to Python data with `json.loads()`.

**Pattern from search_handbook:**
```python
return json.dumps(result, ensure_ascii=False)
```

---

## Verification after coding

After all 9 steps are done, run:
1. `uv run pytest tests/test_module3a.py` to check all 7 tests pass
2. `uv run tools_check.py --as E017` to verify E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` to verify E012 sees EXP-0031 and EXP-0027
4. `uv run check.py` to check the full desk still works
