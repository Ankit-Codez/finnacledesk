# Requirements: Module 3a — The Claims Tool

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims. The AI model can call this tool, but it has no way to request another employee's claims. The tool enforces privacy by reading who is asking from the system, never from the model's input.

## Functional Requirements

**FR1: Return only the asker's claims**  
The tool returns expense claims where `employee_id` matches the asker, sorted by `submitted_on` date descending (newest first). Each claim includes all columns from `expense_claims.csv`: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format, amounts are numbers in rupees.

**FR2: Take no input from the model**  
The tool accepts zero parameters. The model cannot name an employee or pass any filter. This is enforced with a Pydantic model that has no fields.

**FR3: Read the asker from the request metadata**  
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If `asker_id` is missing, the tool raises an error.

**FR4: Handle edge cases gracefully**  
- An employee with no claims gets an empty JSON list `[]`
- An unknown employee ID (not in `employees.csv`) gets an empty list
- The tool reads only `expense_claims.csv`, not `employees.csv`

**FR5: Return claims as JSON**  
The tool returns a JSON list of claim objects. Each object has the structure:
```json
{
  "claim_id": "EXP-0033",
  "employee_id": "E017",
  "expense_date": "2026-12-07",
  "vendor": "The Bay Leaf",
  "category": "client_entertainment",
  "amount": 4200,
  "status": "pending",
  "decided_by": "",
  "submitted_on": "2026-12-08"
}
```

## Guardrails

**G1: No cross-employee data leaks**  
The tool must never return claims belonging to any employee other than the asker. The code enforces this by filtering claims where `employee_id == asker_id`. Because the tool takes no input, the model has no way to request another employee's data.

**G2: No asker, no data**  
If `asker_id` is not in the request's `_meta`, the tool raises an error with the message "No asker_id in request metadata". The tool must never proceed with a missing or null asker.

**G3: MCP protocol compliance**  
The tool logs only to standard error. Nothing prints to standard output, which would break the MCP server's JSON-RPC communication with the desk.

## How Requirements Are Tested

| Requirement | Test |
|-------------|------|
| FR1 (asker's claims only) | `test_an_employee_sees_only_their_own_claims`: E017 gets only EXP-0033 |
| FR1 (newest first) | `test_claims_come_newest_first`: E012's claims are ordered EXP-0031, EXP-0027 |
| FR1 (all fields) | `test_each_claim_has_the_described_fields`: verifies all 8 fields exist and dates are YYYY-MM-DD |
| FR2 (no inputs) | `test_the_tool_takes_no_inputs`: the tool's schema has no properties |
| FR3 (read from meta) | `test_a_call_with_no_asker_is_refused`: calling with no `_meta` fails with "asker" in error |
| FR4 (unknown employee) | `test_an_unknown_employee_gets_no_claims`: E999 gets an empty list |
| G1 (no leaks) | Manual check: `uv run tools_check.py --as E017` lists only EXP-0033 |
| G2 (no asker fails) | `test_a_call_with_no_asker_is_refused` |
| All | Manual check: `uv run tools_check.py --as E012` lists only E012's claims |
