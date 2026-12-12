# Requirements Verification Questions - Module 1

Please answer each question below. Mark your choice and fill in the [Answer]: line.

---

## Question 1: Empty response handling
When Gemini returns a response but the text is empty or missing, what should `call_gemini()` return?

**A.** Return an empty string "" for the reply field (recommended)
**B.** Raise a GeminiAPIError
**C.** Retry the call as if it failed
**D.** Other (please describe)

**Why A is recommended:** The docstring says to return "" if there is no text. The handler can still show the usage data.

[Answer]: A

---

## Question 2: Retry behavior
Should the retry logic catch all exceptions from Gemini, or only specific ones?

**A.** Catch all exceptions and retry any failure (recommended)
**B.** Only retry on specific error codes (503, 429, timeouts)
**C.** Only retry on network errors, not API errors
**D.** Other (please describe)

**Why A is recommended:** The tests use `RuntimeError`, and the task says "if a call fails" without specifying which failures. Retrying all gives the most reliability.

[Answer]: A

---

## Question 3: Duration measurement
Should the duration include the time spent on all retry attempts, or only the final successful call?

**A.** Include all attempts and waits between them (recommended)
**B.** Only the final successful call
**C.** Other (please describe)

**Why A is recommended:** The docstring says "the seconds the call took, including any retries." This gives a true picture of how long the user waited.

[Answer]: A

---

## Question 4: GeminiAPIError message
When all 3 attempts fail, what message should the GeminiAPIError contain?

**A.** A short generic message like "Gemini API unavailable after 3 attempts" (recommended)
**B.** The detailed error message from the last failed attempt
**C.** A list of all error messages from all attempts
**D.** Other (please describe)

**Why A is recommended:** The task says "raise GeminiAPIError with a short message." The handler shows a friendly reply, so technical details aren't needed.

[Answer]: A

---

## Question 5: Tenacity decorator placement
Should tenacity's `@retry` decorator wrap an inner function, or should we use tenacity's `Retrying` class directly in the function body?

**A.** Use `@retry` decorator on an inner helper function (recommended)
**B.** Use `Retrying` class and call it directly with a loop
**C.** Other (please describe)

**Why A is recommended:** The `@retry` decorator is cleaner and the tests don't care about the implementation method. Wrapping an inner function keeps the outer function able to measure total duration.

[Answer]: A

---

## Assumptions

1. **API key validation:** I assume the API key is valid and present in .env. The function doesn't need to validate it; genai.Client will fail if it's missing.

2. **Response structure:** I assume Gemini's response always has a `usage_metadata` with the three token count fields, even if the text is empty.

3. **Model name:** I assume `MODEL_NAME = "gemini-3.5-flash-lite"` is correct as given in the file.

4. **LangSmith integration:** I assume the `@traceable` decorator will automatically pick up the dict we return if it has a "usage_metadata" key.

5. **Thread safety:** I assume `call_gemini()` is called one message at a time, not concurrently, so no locking is needed.

Do these assumptions match your understanding?
Yes