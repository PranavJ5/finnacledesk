# Requirements Verification Questions - Module 1

## Question 1: Empty response handling
When Gemini returns a response but the text field is empty or None, what should `call_gemini()` return?

**Options:**
A. Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string for reply  
B. Return `{"reply": None, "usage_metadata": {...}, "duration": ...}` with None  
C. Raise a GeminiAPIError because there's no useful response  
D. Other (please describe)

**Recommended:** A - The handler expects a reply field, and an empty string is safer than None

[Answer]: A

---

## Question 2: Duration measurement across retries
When a call fails and retries, should the duration include the time spent on failed attempts?

**Options:**
A. Yes, include all retry attempts in the total duration  
B. No, only count the successful attempt  
C. Report both: separate durations for each attempt  
D. Other (please describe)

**Recommended:** A - The duration should reflect the total time the caller waited for an answer, including retries

[Answer]: A

---

## Question 3: Which exceptions trigger a retry?
Should the retry logic catch all exceptions, or only specific ones?

**Options:**
A. Retry on any exception (network errors, API errors, timeouts)  
B. Only retry on specific Gemini API errors (rate limits, overload)  
C. Only retry on network-related exceptions  
D. Other (please describe)

**Recommended:** A - Any failure should be retried since we don't know if it's transient. After 3 attempts, give up with GeminiAPIError

[Answer]: A

---

## Question 4: GeminiAPIError message content
When all 3 attempts fail, what should the error message contain?

**Options:**
A. A generic message like "Gemini API unavailable after 3 attempts"  
B. The last exception's error message  
C. A summary of all 3 attempts and their errors  
D. Other (please describe)

**Recommended:** A - Keep it simple and brief, as specified in the rules. The handler will turn it into a friendly message anyway

[Answer]: A

---

## Question 5: Logging during retries
Should the function log retry attempts and failures?

**Options:**
A. Yes, log each retry attempt at INFO level  
B. Yes, log failures at WARNING level  
C. No, stay silent; the @traceable decorator handles observability  
D. Other (please describe)

**Recommended:** C - The existing logger setup and @traceable decorator provide tracing. The function should focus on its core job

[Answer]: C

---

## Assumptions

1. **API key validation**: The function assumes `GEMINI_API_KEY` exists in `.env` and is valid. If it's missing or invalid, the genai.Client call will fail and trigger retries, eventually raising GeminiAPIError.

2. **Response structure**: The function assumes Gemini's response will have a `.text` attribute and a `.usage_metadata` object with `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when the call succeeds.

3. **System instruction format**: The function passes the `system_instruction` string directly to `GenerateContentConfig`. We assume this is the correct format expected by the google-genai library.

4. **Timing precision**: Duration will be measured with Python's `time.time()`, giving sub-second precision. This is sufficient for LangSmith cost tracking.

5. **Tenacity decorator placement**: The `@retry` decorator from tenacity will be placed inside the function (wrapping an inner call) rather than decorating `call_gemini()` itself, to preserve the `@traceable` decorator's behavior.
