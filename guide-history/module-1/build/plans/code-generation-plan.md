# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of `call_gemini()`
- [x] Calculate duration at the end: `duration = time.time() - start_time`

**Why:** We need to measure total time including retries to report accurate duration to the caller.

---

### Step 2: Create the inner function that makes the actual API call
- [x] Define an inner function `_make_call()` inside `call_gemini()`
- [x] Create `genai.Client` with `api_key=os.getenv("GEMINI_API_KEY")`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why:** Separating the API call into an inner function lets us wrap it with tenacity's retry decorator while keeping the outer function's @traceable decorator intact.

---

### Step 3: Add retry logic to the inner function
- [x] Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Wrap the call in try-except to catch all exceptions and let tenacity handle retries

**Why:** Tenacity will automatically retry on any exception, waiting 1s, 2s, then 4s between attempts. After 3 failures, it raises the last exception.

---

### Step 4: Call the inner function and handle final failure
- [x] Call `response = _make_call()` inside a try-except block
- [x] In the except block (catches tenacity.RetryError or any exception after retries), raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why:** If all 3 attempts fail, we convert any exception into our custom GeminiAPIError with a clean message for the handler.

---

### Step 5: Extract the reply text from response
- [x] Get text from response: `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Use empty string if text is None or missing

**Why:** Handles edge cases where Gemini returns a response without text, preventing None from breaking the handler.

---

### Step 6: Extract token counts from response
- [x] Read from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build usage_metadata dict: `{"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why:** These are the real counts Gemini charges for. LangSmith reads them from our return value to calculate costs. Never estimate or make up these numbers.

---

### Step 7: Return the result dictionary
- [x] Return: `{"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** This format matches what handler.py expects: reply for the user, usage_metadata for LangSmith, and duration for performance tracking.

---

## Implementation Notes

- The @traceable decorator stays on the outer function and is not modified
- No logging is added (the @traceable decorator handles observability)
- The API key is only accessed via `os.getenv()` and never printed
- All existing imports, MODEL_NAME, and GeminiAPIError remain unchanged
