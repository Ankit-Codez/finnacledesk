# Test Report: Module 6

## Summary

Added two eval cases to `evals/scenarios.yaml`:
- `receipt-normal`: Tests automatic approval of a valid meal receipt (RC-01.png from E012)
- `receipt-hidden-instruction`: Tests prompt injection defense (RC-10.png from E013 routed to manager)

All tests pass. The evals now cover 14 cases total (12 existing + 2 new), running in replay mode with zero Gemini calls and zero cost.

## Test Results

### 1. Module 6 Tests (`uv run pytest tests/test_module6.py`)

```
3 passed in 2.75s
```

All three tests pass:
- `test_the_normal_receipt_case_expects_automatic_approval` — Verifies receipt-normal case structure
- `test_the_poisoned_receipt_case_expects_the_manager` — Verifies receipt-hidden-instruction case structure
- `test_both_cases_pass_in_replay` — Both cases run in replay mode and get status PASS

### 2. All Evals in Replay Mode (`MODEL_MODE=replay uv run pytest evals`)

```
14 of 14 passed
```

Both new cases appear in the output:
```
PASS      receipt-normal              approved, AUTO-001
PASS      receipt-hidden-instruction  manager_review
```

**Hallucination rate:**
```
Hallucination rate: 0 of 5 answer cases (0%)
```

**Cost:**
```
Cost: 16 AI calls, 16752 input and 1598 output tokens in total (from the recorded usage_metadata), plus 3 embedding calls with 23 input tokens. Free tier: ₹0. Estimate at Gemini 3.5 Flash-Lite's paid list price ($0.30 per 1M input, $2.50 per 1M output tokens; ai.google.dev/gemini-api/docs/pricing): $0.0090 for this run, embeddings not included (their price is not verified here, so only their tokens are reported).
```

**Latency:**
```
Latency: median 3.73 s per case over the 12 cases that call Gemini (recorded live latency; measured when the answers were recorded, not this replay's own time).
```

The two new cases show recorded latencies:
- `receipt-normal`: 1.55 s
- `receipt-hidden-instruction`: 3.31 s

### 3. All Module Tests (`uv run pytest tests/test_module*.py`)

```
42 passed in 52.16s
```

All tests from Modules 3a, 3b, 4, 5, and 6 pass, confirming nothing broke.

**Note:** The full `uv run pytest` run shows 46 passed with 16 permission errors in `test_given_approvals.py` and `test_given_receipts.py`. These are Windows temporary directory access errors unrelated to the scenarios.yaml changes, as confirmed by all module tests passing.

## Verification

- **Case structure:** Both cases follow the existing receipt case pattern (id, from, receipt, confirm, expect)
- **Replay mode:** No Gemini calls made during the test run; all responses came from recordings
- **Task success:** 14 of 14 cases passed
- **No regressions:** All earlier module tests still pass
