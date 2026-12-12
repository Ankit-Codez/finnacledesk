# Requirements Verification Questions: Module 2

Please answer each question by marking your chosen option or filling in "Other". I'll use your answers to write the requirements.

---

## Q1: Rule text boundaries

When splitting the handbook, a rule's text runs from the end of its heading to the start of the next heading. What should happen with leading and trailing whitespace in each rule's text?

- **A. Strip it completely (recommended)** — cleaner passages for embedding and display
- B. Keep all whitespace as-is — preserve the exact format
- C. Strip leading only — keep trailing newlines
- D. Other (please describe)

**Why I recommend A:** Clean text without extra whitespace makes better embeddings and looks better when shown to users.

[Answer]: A

---

## Q2: Score calculation from Chroma distance

Chroma returns a cosine distance (0 means identical, 2 means opposite). The score we show should be `1 - distance`. What if the distance is somehow negative or above 2 (which shouldn't happen, but libraries have bugs)?

- **A. Clamp to [0, 1] range (recommended)** — `max(0, min(1, 1 - distance))`
- B. Raise an error — strict validation
- C. Trust Chroma completely — just return `1 - distance`
- D. Other (please describe)

**Why I recommend A:** Defensive coding that keeps the score meaningful without breaking if Chroma behaves unexpectedly.

[Answer]: A

---

## Q3: Multiple mentions of the same rule ID

If a reply mentions FIN-001 three times, should `found_rule_ids()` return it three times or once?

- **A. Once, in order of first mention (recommended)** — cleaner list, no duplicates
- B. Once per mention — shows how often the rule was cited
- C. Once, alphabetically sorted — consistent ordering
- D. Other (please describe)

**Why I recommend A:** The citations list in the UI shows each source once, so duplicates would be confusing. Order of first mention matches how a reader encounters them.

[Answer]: A

---

## Q4: Case sensitivity in rule ID matching

The handbook uses uppercase rule IDs like FIN-001. If Gemini writes "fin-001" or "Fin-001" in the reply, should we match it?

- **A. Case-insensitive matching (recommended)** — more robust against Gemini variations
- B. Exact case only — strict matching
- C. Normalize both to uppercase before comparing — explicit handling
- D. Other (please describe)

**Why I recommend A:** Gemini might vary capitalization. We want to catch all references to the same rule.

[Answer]: B 

---

## Q5: Partial rule ID matches

The pattern `\b[A-Z]+-\d{3}\b` matches complete rule IDs with word boundaries. Should we also catch rule IDs inside other text, like "perFIN-001policy" (probably not what we want)?

- **A. Word boundaries only (recommended)** — the pattern already has `\b`, which is correct
- B. Match anywhere in text — more permissive
- C. Require surrounding spaces — stricter than word boundaries
- D. Other (please describe)

**Why I recommend A:** Word boundaries correctly match "FIN-001" in "Per FIN-001, meals..." but not in "perFIN-001policy". This is the right behavior.

[Answer]: A

---

## Q6: Empty or whitespace-only rules

If the handbook has a heading with no text before the next heading (empty rule), should we include it in the index?

- **A. Skip rules with empty text (recommended)** — no point indexing nothing
- B. Include with empty string — preserve structure
- C. Raise an error — strict validation
- D. Other (please describe)

**Why I recommend A:** An empty passage has no information to retrieve. Skipping it keeps the index clean.

[Answer]: A

---

## Assumptions

Based on the code and tests, I'm making these assumptions (let me know if any are wrong):

1. **The handbook format is stable:** Every rule has the exact heading format `### **RULE-ID Title**` that `RULE_ID_PATTERN` matches.

2. **Chroma is already set up:** The collection uses cosine distance (set in `build_index.py`), and `open_collection()` returns a working collection.

3. **The TOP_K constant is 5:** This is defined in `handbook_search.py` and means every search returns up to 5 passages.

4. **Rule IDs are unique:** No two rules share the same ID in the handbook.

5. **The tests are the contract:** If the tests pass, the functions work correctly. The locked tests define correct behavior.

Are these assumptions correct?

[Answer]: Yes
