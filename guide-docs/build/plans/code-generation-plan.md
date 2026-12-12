# Code Generation Plan - Module 1

## Steps to implement `call_gemini()` in `gemini_client.py`

- [x] **Step 1:** Remove the `NotImplementedError` line and add duration tracking setup (record start time with `time.time()`)

- [x] **Step 2:** Define an inner helper function `_make_call()` that creates the Gemini client and calls `generate_content()` with the model name, message text, and system instruction in the config

- [x] **Step 3:** Decorate the inner helper function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to handle retries with exponential backoff

- [x] **Step 4:** Add a try-except block around calling the helper function to catch `RetryError` (when all 3 attempts fail) and raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts"

- [x] **Step 5:** Calculate the total duration (end time minus start time) after the call completes or fails

- [x] **Step 6:** Extract the reply text from the response (use `getattr(response, 'text', '')` to safely get text or empty string)

- [x] **Step 7:** Extract the three token counts from `response.usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)

- [x] **Step 8:** Build and return the result dict with keys: `reply`, `usage_metadata` (containing input_tokens, output_tokens, total_tokens), and `duration`

## Why this order

The steps follow the logical flow: set up timing, define the retriable API call, handle failures, measure duration, extract data, and return the result. The inner function pattern keeps the retry logic clean while letting the outer function measure the total time including all attempts and waits.
