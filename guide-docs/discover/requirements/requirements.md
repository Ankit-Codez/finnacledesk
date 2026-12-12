# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` so FinnacleDesk can send employee questions to Google's Gemini API and show accurate replies with real token counts and cost information.

## Functional Requirements

### FR1: Call Gemini with the given API pattern
The function must call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with the specified model, message, and system instruction. The system instruction tells Gemini it's FinnacleDesk and sets its tone.

**How it will be tested:** Test suite checks that the call sends the right model name, message text, and system instruction in the correct format (`GenerateContentConfig`).

### FR2: Return the reply text
The function must extract Gemini's answer from the response and return it in the "reply" field. If the response has no text, return an empty string "".

**How it will be tested:** Test suite verifies the returned dict has a "reply" key with Gemini's text. Manual test with `ask.py` shows a readable answer.

### FR3: Return real token counts
The function must read three token counts from the response's `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) and return them as "input_tokens", "output_tokens", "total_tokens" in the "usage_metadata" field. These numbers come from Gemini, not estimates or calculations. LangSmith uses these counts to calculate cost.

**How it will be tested:** Test suite checks the returned counts match what Gemini provided. Manual test with `ask.py` shows non-zero token counts in the usage section.

### FR4: Measure total duration
The function must time how long the call takes, including all retry attempts and waits, and return the duration in seconds in the "duration" field. This shows the employee how long they waited.

**How it will be tested:** Test suite checks that "duration" is a number >= 0. Manual observation confirms it reflects actual wait time.

### FR5: Retry on failure
If the Gemini call fails (any exception), the function must try again, up to 3 attempts total. It must wait longer between each retry (exponential backoff: 1s, 2s, 4s max). Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**How it will be tested:** Test suite simulates one failure followed by success, verifying 2 calls happen. Another test simulates 5 failures and verifies only 3 attempts occur.

### FR6: Raise error after exhausting retries
If all 3 attempts fail, the function must raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts". The handler catches this and shows a friendly message to the employee.

**How it will be tested:** Test suite checks that after 3 failures, `GeminiAPIError` is raised.

## Guardrails

### G1: Never expose the API key
The key is read from `.env` using `os.getenv("GEMINI_API_KEY")` only. The key must never be printed to logs, the terminal, error messages, or written to any file.

**How code enforces it:** The function only passes the key to `genai.Client()`. No print, log, or file write statements touch the key. The final check before commit searches staged files for key patterns and must find nothing.

### G2: Keep given code unchanged
The imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable` decorator, and library versions in `pyproject.toml` are given and must stay as written. Only the body of `call_gemini()` changes.

**How code enforces it:** Only lines inside the function body are added. All other lines remain exactly as given.

### G3: Use accurate token counts only
Token counts come from the response's `usage_metadata` fields, never from estimates, calculations, or placeholder values. This ensures LangSmith cost tracking is accurate.

**How code enforces it:** The code reads `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` directly and returns them unchanged.
