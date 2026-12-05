# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini()` to send a question to Gemini's API, receive its answer with real token usage counts, and retry automatically when the API is temporarily unavailable.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts a message text and system instruction, calls Gemini's API using the specified client and configuration format, and returns the answer text.

**How tested:** `test_it_returns_the_answer()` verifies the reply field contains Gemini's response text.

### FR2: Return real token counts from Gemini's response
The function reads token counts from the response's `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count) and returns them as `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`. Never estimate or invent these numbers.

**How tested:** `test_it_returns_the_real_token_counts()` checks that usage_metadata contains the exact counts from the response.

### FR3: Pass message and system instruction correctly
The function calls `genai.Client` with the API key from environment, then `generate_content()` with MODEL_NAME, the message as contents, and the system instruction in a GenerateContentConfig.

**How tested:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system_instruction are passed correctly.

### FR4: Measure and return call duration
The function tracks how long the API call takes (including any retries) and returns the duration in seconds.

**How tested:** `test_it_reports_how_long_the_call_took()` checks that duration is a positive number.

### FR5: Retry on failure, up to 3 attempts total
If the API call fails for any reason, retry automatically. Use tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` to wait progressively longer between attempts (1s, 2s, 4s).

**How tested:** `test_a_failure_is_retried()` verifies that one failure triggers a second attempt that succeeds.

### FR6: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts". The handler will turn this into a friendly message for the user.

**How tested:** `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR7: Handle empty responses safely
If Gemini returns a response but the text field is empty or None, return an empty string for the reply field. This prevents None from breaking the handler.

**How tested:** Implicit in `test_it_returns_the_answer()` - the function must handle the response structure correctly.

## Guardrails

### G1: Never expose the API key
The GEMINI_API_KEY is read from `.env` via `os.getenv()`. It must never be printed to logs, written to files, or included in error messages.

**How enforced:** 
- Code uses `os.getenv("GEMINI_API_KEY")` only
- No logging or printing of the key
- Finish checklist includes key scan on staged files

### G2: Preserve the @traceable decorator
The existing `@traceable` line above `call_gemini()` must stay unchanged so LangSmith receives token counts and calculates costs correctly.

**How enforced:** Code generation plan specifies not to modify or move the decorator.

### G3: Use specified library versions
Keep all library versions in `pyproject.toml` as given. If a version seems wrong, verify against PyPI rather than changing it.

**How enforced:** Code generation plan specifies no changes to pyproject.toml.

## Out of Scope
- Multi-turn conversations with history (Module 2)
- Image handling (Module 3)
- Streaming responses
- Custom retry strategies beyond the specified exponential backoff
