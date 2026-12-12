# Code Generation Plan: Module 2

## Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches (each match has the rule heading)
- [x] Convert matches to a list and iterate with index to find text boundaries
- [x] For each match at index `i`:
  - Extract `rule_id` from group 1 and `title` from group 2
  - Find start position: right after the match (match.end())
  - Find end position: start of next match if `i+1 < len(matches)`, else end of text
  - Extract text slice: `text[start:end]`
  - Strip whitespace from the text
  - Skip if text is empty after stripping
  - Build `full_content = f"{rule_id} {title}\n\n{text}"`
  - Append dict with keys: `rule_id`, `title`, `text`, `full_content`
- [x] Return the list of rule dicts

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)` to get results
- [x] Parse the query result:
  - Extract `ids[0]`, `distances[0]`, and `metadatas[0]` (Chroma returns lists of lists)
  - Iterate through results using `zip(ids[0], distances[0], metadatas[0])`
- [x] For each result:
  - Calculate score: `max(0.0, min(1.0, 1.0 - distance))`
  - Build passage dict: `{"rule_id": metadata["rule_id"], "title": metadata["title"], "text": metadata["text"], "source": metadata["source"], "score": score}`
- [x] Return the list of passages (already in best-first order from Chroma)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter extracted IDs: keep only those in the passages set
- [x] Remove duplicates while preserving order:
  - Use a dict (preserves insertion order in Python 3.7+): `dict.fromkeys(filtered_ids)`
  - Convert back to list: `list(dict.fromkeys(filtered_ids))`
- [x] Return the deduplicated, ordered list

### Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all tests pass (except live test which is skipped)
- [x] Check the test output shows:
  - `test_the_handbook_splits_into_its_12_rules PASSED`
  - `test_each_rule_has_its_id_title_and_text PASSED`
  - `test_the_closest_rule_comes_first PASSED`
  - `test_passages_are_best_first_with_all_their_fields PASSED`
  - `test_only_rule_ids_the_search_found_are_kept PASSED`
  - `test_a_made_up_rule_is_never_shown_as_a_source PASSED`

### Step 5: Run build_index.py
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created with the index

### Step 6: Test through the CLI (ask.py)
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001 and shows only rules mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)

### Step 7: Run check.py
- [x] Run `uv run check.py` and verify all checks pass
- [x] Confirm output shows all PASS lines for linting and formatting
