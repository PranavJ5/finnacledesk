# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini()` function (currently raises NotImplementedError)

**Why:** This is the only deliverable for Module 1. The function signature, imports, MODEL_NAME, GeminiAPIError class, and @traceable decorator are already in place.

**Changes:**
- Add timing logic to measure call duration including retries
- Create genai.Client with API key from environment
- Implement retry logic using tenacity decorator on an inner function
- Call `client.models.generate_content()` with correct parameters
- Extract token counts from response's usage_metadata
- Handle empty/None text responses by returning empty string
- Raise GeminiAPIError with appropriate message after 3 failures
- Return dict with reply, usage_metadata, and duration

## Files That Will NOT Change

- `handler.py` - already calls `call_gemini()` correctly and handles GeminiAPIError
- `main.py` - FastAPI server routes are complete
- `ask.py` - CLI tool is complete
- `check.py` - validation script is complete
- `ui/` - chat page interface is complete
- `tests/test_module1.py` - locked test file, cannot be modified
- `pyproject.toml` - dependencies and versions are correct as-is
- `.env` - API keys already configured

## Tests to Run

### Unit tests
Run `uv run pytest tests/test_module1.py` to verify:
- Function returns Gemini's answer
- Token counts are read from response metadata (not invented)
- Message and system instruction are passed correctly
- Duration is measured and returned
- Failures trigger retries
- Exactly 3 attempts before raising GeminiAPIError
- Live test with real API (skipped unless RUN_LIVE=1)

### Integration tests
1. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify end-to-end flow through CLI
2. Run `uv run check.py` to verify all system checks pass

### Manual test (mentioned in module prompt)
Test through chat page route: `POST /api/chat` with a test message to verify the desk answers via web interface

## What This Module Will NOT Do

- Multi-turn conversations (Module 2)
- Image handling (Module 3)
- Streaming responses
- Custom error messages beyond "Gemini API unavailable after 3 attempts"
- Logging of retry attempts (relies on @traceable for observability)
- Validation of API key format (lets genai.Client handle invalid keys)
