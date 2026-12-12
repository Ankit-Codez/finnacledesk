# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Change:** Fill in the `split_into_rules()` function.

**Current state:** Raises `NotImplementedError`.

**What it will do:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the cleaned handbook text
- For each match, extract the rule_id (group 1) and title (group 2)
- Extract the text from the end of the current heading to the start of the next heading (or end of document)
- Strip leading and trailing whitespace from the text
- Skip rules with empty text after stripping
- Build the full_content string as `"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

### 2. `handbook_search.py`
**Change:** Fill in the `search()` and `found_rule_ids()` functions.

**Current state:** Both raise `NotImplementedError`.

**What `search()` will do:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query()` with the embedding, requesting `n_results=TOP_K`
- For each result, extract metadata (rule_id, title, text, source) and calculate score as `max(0.0, min(1.0, 1 - distance))`
- Return a list of passage dicts sorted by score descending

**What `found_rule_ids()` will do:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs from the passages list
- Filter the extracted IDs to keep only those in the passages set
- Remove duplicates while preserving order of first mention
- Return the filtered list

## Tests to Write

No new test files needed. The locked tests in `tests/test_module2.py` cover all requirements:
- `test_the_handbook_splits_into_its_12_rules()` — 12 rules extracted
- `test_each_rule_has_its_id_title_and_text()` — correct parsing and boundaries
- `test_the_closest_rule_comes_first()` — search returns best match first
- `test_passages_are_best_first_with_all_their_fields()` — score order and format
- `test_only_rule_ids_the_search_found_are_kept()` — filtering works
- `test_a_made_up_rule_is_never_shown_as_a_source()` — end-to-end check

## What We Will NOT Do

- **Not changing given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()` all stay as-is
- **Not changing handler.py:** The integration with the search is already written
- **Not changing the locked test file:** `tests/test_module2.py` stays unchanged
- **Not adding UI changes:** Module 1's chat page already displays citations; no changes needed
- **Not changing dependencies:** `chromadb` stays at 1.5.9 as pinned

## Work Order

1. Fill `split_into_rules()` in `build_index.py`
2. Fill `search()` in `handbook_search.py`
3. Fill `found_rule_ids()` in `handbook_search.py`
4. Run the tests to verify all three functions work together
