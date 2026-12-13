# Code Generation Plan: Module 3a — The Claims Tool

This plan adds the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`.

## Steps

- [x] **Step 1:** Create the input Pydantic model `GetMyExpenseClaimsInput` with no fields (an empty class)

- [x] **Step 2:** Create a helper function `_load_expense_claims(employee_id: str) -> list[dict]` that:
  - Opens `data/expense_claims.csv` and reads it with `csv.DictReader`
  - Filters rows where `employee_id` matches the parameter
  - Converts the `amount` field from string to int
  - Sorts by `submitted_on` descending (newest first)
  - Returns the list of claim dictionaries

- [x] **Step 3:** Add the `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` that:
  - Has a comprehensive docstring describing what it returns, each field format, and that it takes no input
  - Uses `asker_id_from(ctx)` to get the asker
  - Raises `ValueError("No asker_id in request metadata")` if asker is None
  - Calls `_load_expense_claims(asker_id)`
  - Returns `json.dumps(claims, ensure_ascii=False)`
  - Logs to stderr with `logger.info` who called it

- [x] **Step 4:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass

- [x] **Step 5:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [x] **Step 6:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027

- [x] **Step 7:** Run `uv run check.py` and verify all lines pass

## Technical Notes

- **Why an empty Pydantic model?** FastMCP uses the model to validate and document inputs. An empty model enforces zero parameters and shows the model there are no inputs to provide.

- **Why a helper function?** It separates data loading from the tool's logic, making the code easier to test and understand. The tool itself just handles the asker check and JSON conversion.

- **Why sort after filtering?** Python's `sorted()` is fast enough for a small dataset (6 claims total), and this approach is simpler than maintaining a separate index.

- **Why `ensure_ascii=False` in json.dumps?** The handbook search tool uses this pattern. It allows Unicode characters (like employee names) to pass through correctly.

- **Why ValueError for missing asker?** It's a standard Python exception. The MCP library catches it and returns an error response with `isError=True`.
