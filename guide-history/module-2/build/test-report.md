# Test Report: Module 2

All tests completed successfully. All success criteria met.

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** `6 passed, 1 skipped in 3.39s`

All six tests passed:
- ✅ `test_the_handbook_splits_into_its_12_rules` — 12 rules extracted correctly
- ✅ `test_each_rule_has_its_id_title_and_text` — FIN-001 has correct title, text boundaries
- ✅ `test_the_closest_rule_comes_first` — Best match comes first with score > 0.99
- ✅ `test_passages_are_best_first_with_all_their_fields` — Scores descending, all fields present
- ✅ `test_only_rule_ids_the_search_found_are_kept` — FIN-099 filtered out, FIN-001 kept
- ✅ `test_a_made_up_rule_is_never_shown_as_a_source` — End-to-end: no made-up citations

The live test was skipped (requires RUN_LIVE=1), as expected.

## Index Build

**Command:** `uv run build_index.py`

**Result:** `Rules indexed: 12`

The build successfully:
- Downloaded the handbook from Google Docs
- Split it into 12 rules
- Generated embeddings for each rule
- Stored them in ChromaDB at `chroma_data/`

**Final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

## CLI Tests

### Test 1: Real rule citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Success

The response:
- Cited FIN-001 in the reply text
- Showed FIN-001 in the citations array
- Did not show HR-017 (mentioned but not found in search)
- Confidence level: "verified" with score 0.71

**Citations excerpt:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

### Test 2: Made-up rule rejection

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ Success

The response:
- Correctly stated the rule doesn't exist: "The provided handbook passages do not contain a rule with the ID FIN-099"
- No citations array in the response (empty citations)
- Confidence level: "unsure" with note "The answer cites no handbook rule."

This confirms that made-up rule IDs never appear as sources.

## Integration Checks

**Command:** `uv run check.py`

**Result:** `8/8 checks passed`

All checks passed:
- ✅ All .env settings have values
- ✅ GET / returns the chat page
- ✅ GET /api/employees returns staff list
- ✅ POST /api/chat returns reply, steps, usage
- ✅ Gemini answers test question
- ✅ LangSmith tracing is configured
- ✅ handle() returns a reply
- ✅ Handbook index exists

**Final output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Summary

All five success criteria met:
1. ✅ pytest tests pass (6 passed, 1 skipped)
2. ✅ build_index.py ends with "Rules indexed: 12"
3. ✅ Meal limit question cites FIN-001 only
4. ✅ FIN-099 (made-up) has no citation
5. ✅ check.py passes all 8 checks

The three functions work correctly:
- `split_into_rules()` extracts 12 rules with proper boundaries
- `search()` returns the 5 closest passages with scores 0-1
- `found_rule_ids()` filters out made-up rule IDs, keeping only found rules in order
