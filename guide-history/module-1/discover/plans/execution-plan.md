# Execution Plan - Module 1

## Files to change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini()` function (currently raises `NotImplementedError`)

**What it will do:**
- Create a Gemini client with the API key from `.env`
- Define an inner helper function decorated with `@retry` that calls `generate_content()`
- Measure the total duration from start to finish
- Extract the reply text (or "" if missing)
- Extract the three token counts from `usage_metadata`
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If all 3 retry attempts fail, raise `GeminiAPIError`

**Lines affected:** Approximately 25-30 lines inside the function body (lines after the docstring)

**Dependencies:** None - this is the only file that changes

## Tests to write

No new test files. The existing `tests/test_module1.py` already has all tests needed:
- Returns the answer text
- Returns real token counts
- Sends the question and instruction correctly
- Reports duration
- Retries on failure
- Gives up after 3 attempts
- Live test with real Gemini (runs only when `RUN_LIVE=1`)

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 6 non-live tests must pass
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print a reply with token counts
3. **Full check:** `uv run check.py` - all 7 checks must pass

## What we will NOT do

- Not changing any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, test file)
- Not changing imports, `MODEL_NAME`, `GeminiAPIError`, or the `@traceable` decorator
- Not adding logging of the API key
- Not adding new library dependencies (tenacity is already in `pyproject.toml`)
- Not handling conversation history (that's Module 3)
- Not handling images (Module 2)
