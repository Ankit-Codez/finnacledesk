# Requirements: Module 2 — RAG Handbook Search

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk: search the Finance handbook for rules relevant to each question, give those rules to Gemini as context, and show only the rules the search actually found as sources. This prevents Gemini from inventing rule IDs like FIN-099 that don't exist.

## Functional Requirements

### FR1: Split handbook into rules
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of rule dictionaries, one per rule, in handbook order.

**Each rule dict contains:**
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped
- `full_content`: the text that will be embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**Behavior:**
- Use the given `RULE_ID_PATTERN` regex to find rules: it matches headings like `### **FIN-001 Meals**`
- Group 1 is the rule ID, group 2 is the title
- Skip any rule whose text is empty or whitespace-only after stripping
- Return rules in the order they appear in the handbook

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks that FIN-001 has title "Meals", contains "2,500", and doesn't contain "FIN-003" (proving it stops at the next heading).

### FR2: Search for relevant passages
`search(question)` in `handbook_search.py` finds the TOP_K (5) handbook passages most relevant to the question, using vector similarity.

**Returns:** A list of up to 5 passage dicts, best match first. Each passage dict contains:
- `rule_id`, `title`, `text`, `source`: copied from the passage's Chroma metadata
- `score`: similarity score from 0.0 (unrelated) to 1.0 (identical), calculated as `1 - distance` where distance is the cosine distance Chroma returns, clamped to [0, 1]

**Behavior:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `n_results=TOP_K`
- For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- Return passages sorted by score descending (best first)

**Test:** `test_the_closest_rule_comes_first()` uses a fake index and embedder, checks that the closest passage is first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending order, scores in [0, 1], and that all required fields are present.

### FR3: Filter reply citations to found rules
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs that Gemini mentioned in its reply, keeping only IDs the search actually found, in the order the reply first mentions them.

**Returns:** A list of rule ID strings (e.g., `["FIN-001", "FIN-003"]`), deduplicated, in order of first mention in the reply.

**Behavior:**
- Use the given `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply
- Match case-sensitively (only uppercase IDs like FIN-001, not fin-001)
- Keep only IDs that appear in the `passages` list (check each passage's `rule_id` field)
- Return in order of first mention, with duplicates removed
- If no matches, return an empty list

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (made-up) is filtered out but FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` is an end-to-end test that checks the full handler flow.

## Guardrails

**G1: No hallucinated sources**  
The desk must never show a rule ID that the search didn't find. If Gemini invents FIN-099, it doesn't appear in the citations list.  
**Enforced by:** `found_rule_ids()` filters the reply's citations against the passages the search returned. The test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies this.

**G2: API keys stay private**  
The Gemini API key must never be printed, logged to console, or included in test output.  
**Enforced by:** Keys are loaded from `.env` and used only in API calls. The module 2 tests use a fake embedder and don't need a real key. The key check at Finish scans staged files for leaked keys.

**G3: Preserve existing behavior**  
Module 1's message handling and token counting must continue to work exactly as before.  
**Enforced by:** We only fill three functions; we don't change `handler.py`, `gemini_client.py`, or any other existing logic. The given files are used as-is.

## How Each Requirement Will Be Tested

| Requirement | Test | What It Checks |
|-------------|------|----------------|
| FR1: Split handbook | `test_the_handbook_splits_into_its_12_rules` | 12 rules with valid IDs |
| FR1: Rule boundaries | `test_each_rule_has_its_id_title_and_text` | FIN-001 has correct title, contains its text, stops at next heading |
| FR2: Search returns best matches | `test_the_closest_rule_comes_first` | Closest passage is first, score > 0.99 |
| FR2: Passage format | `test_passages_are_best_first_with_all_their_fields` | Descending score order, all fields present, scores in [0, 1] |
| FR3: Filter made-up IDs | `test_only_rule_ids_the_search_found_are_kept` | FIN-099 excluded, FIN-001 included |
| G1: No hallucinated sources | `test_a_made_up_rule_is_never_shown_as_a_source` | End-to-end: reply cites FIN-099 but it's not shown |
| All requirements | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| All requirements | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001, shows only real rules |
| All requirements | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for made-up FIN-099 |
| All requirements | `uv run check.py` | Linting and formatting pass |
