# G.U.I.D.E. State: Module 2

**Current stage:** Finish  
**Stages completed:** Start, Requirements, Execution Plan, Code Generation Plan, Code and Test Run

## Module Complete

All three functions implemented and tested:
1. `split_into_rules()` in `build_index.py` — extracts 12 rules with proper boundaries
2. `search()` in `handbook_search.py` — returns top 5 passages with scores 0-1
3. `found_rule_ids()` in `handbook_search.py` — filters to only found rules in order

All success criteria met:
- ✅ pytest tests pass (6 passed, 1 skipped)
- ✅ build_index.py ends with "Rules indexed: 12"
- ✅ Meal limit question cites FIN-001 only
- ✅ FIN-099 (made-up) has no citation
- ✅ check.py passes all 8 checks

**Next:** Finish stage — audit entry, key check, commit

## About this module

Module 2 adds retrieval-augmented generation (RAG): the desk searches the Finance handbook and grounds Gemini's answers in its rules, showing only rules the search actually found as sources.

**The three functions to fill:**
1. `split_into_rules(text)` in `build_index.py`
2. `search(question)` in `handbook_search.py`
3. `found_rule_ids(reply, passages)` in `handbook_search.py`

**Next:** Requirements stage
