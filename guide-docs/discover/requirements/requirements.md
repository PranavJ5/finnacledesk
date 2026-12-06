# Module 3b: Requirements

## Goal

Add an AI agent to FinnacleDesk that uses tools to answer employee questions. The agent must enforce two critical guardrails in code (not just prompts, which can be bypassed): (1) refuse questions about other employees' data before any AI call, and (2) stop after 4 AI calls to prevent runaway loops.

## Functional Requirements

### FR1: Guard - Employee ID detection
The guard must detect employee IDs in the message text. Employee IDs follow the pattern: letter E (uppercase or lowercase) followed by exactly 3 digits (e.g., E012, e012, E017).

**Pattern:** Use regex `r'\b[Ee]\d{3}\b'` with word boundaries to match E012, e012, etc., without false matches.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims", "show me e012's claims", "What did E013 claim?"

### FR2: Guard - Refuse other employees' IDs
If the message contains any employee ID other than the asker's own ID (case-insensitive comparison), return a refusal. If the message contains no IDs or only the asker's own ID, return None to allow it through.

**Structure:** Return `{"title": "...", "reason": "..."}` or `None`

**Tests:**
- `test_the_guard_refuses_another_employees_id`: E017 asking about E012 → refused
- `test_the_guard_lets_through_no_id_or_the_askers_own`: E017 asking about E017 → allowed

### FR3: Guard - No AI or tool calls for refused messages
When the guard refuses a message, handler.py returns immediately with a refusal response. The message never reaches the agent, so no AI calls or tool calls are made.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies `model.calls == 0` and steps contain only `["refusal"]`

### FR4: Agent - LangGraph state structure
The agent uses a LangGraph StateGraph with a TypedDict containing:
- `conversation`: list of `types.Content` objects (user and model messages)
- `reply`: final answer text (str)
- `steps`: list of dicts describing what happened (ai_step and tool_step)
- `ai_calls`: count of AI calls made (int)
- `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls (int)
- `tool_results`: list of `{"name": str, "data": any}` for citations

**Test:** Return structure verified in `test_the_agent_calls_the_tool_then_answers`

### FR5: Agent - Model step (node)
The model step:
1. Calls `await call_model(state["conversation"], tools)` with the conversation so far
2. Appends the returned `content` to the conversation
3. Increments `ai_calls` by 1
4. Accumulates tokens from `usage_metadata`
5. Appends an `ai_step()` to the steps list
6. If the result has `text`, stores it in `reply`

**Why in node:** State changes must happen in nodes, not edges (LangGraph requirement)

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies ai_calls == 2

### FR6: Agent - Tool step (node)
The tool step:
1. For each tool call in the last model result, calls `await call_tool(session, name, arguments, asker_id)`
2. Appends a `tool_step()` for each tool call
3. Stores tool results as `{"name": tool_name, "data": result}` in `tool_results`
4. Creates a tool reply message with `tool_reply(calls_and_results)` and appends it to conversation

**Why in node:** State changes must happen in nodes, not edges

**Test:** `test_the_agent_calls_the_tool_then_answers` verifies tool was called and EXP-0033 appears in results

### FR7: Agent - Routing edge from model step
After the model step, the routing edge examines the state and returns:
- `"tools"` if `tool_calls` exist AND `ai_calls < MAX_AI_CALLS` (4)
- `END` otherwise (got final answer OR hit the limit)

**Edge only reads state:** The edge doesn't modify state, only decides where to go next

**Tests:**
- `test_the_agent_stops_after_four_ai_calls`: model keeps asking for tools but agent stops at 4
- Routing verified in all tests by checking step sequence

### FR8: Agent - Return from tools to model
After the tool step, the edge always returns to the model step (unconditional).

**Flow:** model → tools → model → tools → model (until answer or limit)

**Test:** `test_the_steps_are_in_the_order_they_happened` checks `["ai", "tool", "ai"]`

### FR9: Agent - Steps in chronological order
The steps list contains ai_step and tool_step dicts in the order they happened: AI call 1, tool calls, AI call 2, tool calls, final AI call.

**Test:** `test_the_steps_are_in_the_order_they_happened` verifies `kinds == ["ai", "tool", "ai"]`

### FR10: Agent - Token accumulation
Sum `input_tokens`, `output_tokens`, and `total_tokens` from the `usage_metadata` of each AI call.

**Test:** `test_the_tokens_are_added_up` with 2 AI calls expects (200, 40, 240)

### FR11: Agent - Return structure
The agent returns a dict with:
```python
{
    "reply": str,  # final answer or "" if stopped at limit
    "steps": list[dict],  # chronological ai_step and tool_step
    "ai_calls": int,
    "input_tokens": int,
    "output_tokens": int,
    "total_tokens": int,
    "tool_results": list[dict],  # for citations
}
```

**Test:** All tests verify this structure

### FR12: Through the chat page
The agent must work when called through the chat page's `/api/chat` route with two messages in a row (each gets its own MCP connection).

**Test:** `test_two_messages_in_a_row_through_the_chat_page` sends 2 requests and verifies both work

## Guardrails

### G1: Cross-employee data access prevention
**Rule:** An employee must never see another employee's claims, regardless of how the question is worded.

**How enforced:** The guard pattern-matches employee IDs in the message text. If any ID other than the asker's own appears, the message is refused before any AI call. The guard is code-based (regex), not prompt-based, so it cannot be talked out of the rule.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the message goes nowhere

### G2: Runaway loop prevention
**Rule:** The agent must stop after 4 AI calls per message, even if the model keeps requesting tools.

**How enforced:** The agent tracks `ai_calls` in state (incremented in the model node). The routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another tool call. This is code-enforced, not prompt-based.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives a model that never stops asking for tools; the agent stops anyway after 4 calls

### G3: State immutability in edges
**Rule:** LangGraph ignores state changes made in edges. State must only be modified in nodes (steps).

**How enforced:** All state updates (incrementing ai_calls, appending steps, accumulating tokens, updating conversation) happen in the model_step and tool_step functions, never in routing edges.

**Why critical:** Violating this would result in lost data (e.g., reply being empty even though the model provided one).

## Success Criteria

The module is done when all of these are true, with real output shown:

1. `uv run pytest tests/test_module3b.py` passes all tests
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (uses search_handbook tool)
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (uses get_my_expense_claims tool)
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool calls
5. `uv run check.py` passes every line
