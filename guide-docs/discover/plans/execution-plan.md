# Execution Plan: Module 3a — The Claims Tool

## Files to Change

**1. `finnacle_mcp_server/server.py`**  
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application code change.

## Work Units

This module has one unit of work:

### Unit 1: Add the claims tool to the MCP server

**Add to `server.py`:**
1. A Pydantic model (empty, to enforce zero inputs)
2. A helper function to read and filter `data/expense_claims.csv`
3. The `@mcp.tool()` decorated function `get_my_expense_claims`

The tool will:
- Use `asker_id_from(ctx)` to get who is asking (this function already exists)
- Raise an error if `asker_id` is None
- Read `data/expense_claims.csv` using Python's `csv` module
- Filter rows where `employee_id` matches the asker
- Sort by `submitted_on` date descending (newest first)
- Convert `amount` to a number
- Return the result as a JSON string

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has all the tests needed.

## Tests to Run

1. `uv run pytest tests/test_module3a.py` — all 7 tests must pass
2. `uv run tools_check.py --as E017` — must list only EXP-0033
3. `uv run tools_check.py --as E012` — must list only E012's claims (EXP-0031, EXP-0027)
4. `uv run check.py` — all checks must pass

## What This Plan Does NOT Include

- No changes to `mcp_runtime.py` (already works)
- No changes to `handler.py` or the chat page (Module 3b will add the agent that calls this tool)
- No caching of CSV data (the files are small)
- No validation that the employee exists in `employees.csv` (by design: unknown IDs get an empty list)

## Order of Work

1. Write the code in `server.py`
2. Run all four test commands
3. Fix any failures
4. Verify the checklist items

This is a single, small deliverable with clear tests.
