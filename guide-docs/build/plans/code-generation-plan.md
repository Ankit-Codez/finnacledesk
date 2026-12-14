# Code Generation Plan: Module 6

## Steps

- [x] **Step 1:** Read the current `evals/scenarios.yaml` to find where the `manager-decides` case ends
- [x] **Step 2:** Add the `receipt-normal` case after `manager-decides` with proper indentation (two spaces for list items, four spaces for nested fields)
- [x] **Step 3:** Add the `receipt-hidden-instruction` case after `receipt-normal` with the same indentation
- [x] **Step 4:** Run `uv run pytest tests/test_module6.py` to verify the cases are structured correctly
- [x] **Step 5:** Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass and see the metrics
- [x] **Step 6:** Run `uv run pytest` to confirm all tests pass
- [x] **Step 7:** Write a short test report quoting the real output from all three commands
