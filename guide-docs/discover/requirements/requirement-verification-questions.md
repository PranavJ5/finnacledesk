# Module 3b: Requirement Verification Questions

## Question 1: Employee ID pattern matching in the guard
The guard must detect employee IDs in messages. What pattern should it match?

**Options:**
A. Only exact uppercase format like "E012" (letter E followed by exactly 3 digits)
B. Uppercase or lowercase, like "E012" or "e012"
C. Any letter followed by digits, like "E012", "A123", "X999"
D. Only specific known employee IDs from the CSV

**Recommendation:** B - The test shows both "E012" and "e012" should be caught. The pattern is specifically E followed by 3 digits (case-insensitive), as that's what the FinWorks staff IDs look like.

[Answer]: B

---

## Question 2: What should the guard refuse?
When should the guard return a refusal instead of None?

**Options:**
A. Any message containing any employee ID
B. Messages containing employee IDs other than the asker's own ID
C. Messages containing employee IDs other than the asker's own ID, case-insensitive
D. Only messages explicitly asking for another employee's data

**Recommendation:** C - The test shows "Show me E017's claims" from E017 should pass (asker's own ID), but "Show me E012's claims" from E017 should fail. The comparison must be case-insensitive since "e012" should also be caught.

[Answer]: C

---

## Question 3: Refusal message structure
What should the guard return when refusing?

**Options:**
A. A string explaining why it was refused
B. `{"title": "...", "reason": "..."}`
C. `{"error": "...", "message": "..."}`
D. Just `False` or `True`

**Recommendation:** B - The function signature shows `dict | None`, and the test checks `refusal.get("title")` and `refusal.get("reason")`. The handler also expects this structure.

[Answer]: B

---

## Question 4: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
A. Only conversation (list of Content objects)
B. conversation, reply, steps, ai_calls, tokens, tool_results
C. messages, tools, response
D. Let LangGraph infer the state automatically

**Recommendation:** B - The agent needs to track: the conversation history (list of Content), the final reply text, the steps list, AI call count for the 4-call limit, token counts to sum up, and tool results for citations. All of these accumulate during the graph execution.

[Answer]: B

---

## Question 5: When to route from model step to tool step
After the model step, when should the edge route to the tool step?

**Options:**
A. Always route to tool step
B. If `model_result["tool_calls"]` is not empty
C. If tool_calls exist AND ai_calls < MAX_AI_CALLS
D. If tool_calls exist OR ai_calls >= MAX_AI_CALLS

**Recommendation:** C - The test shows the agent must stop after 4 AI calls even if the model keeps asking for tools. The edge must check both conditions: tools were requested AND we haven't hit the limit yet.

[Answer]: C

---

## Question 6: When to end the graph
When should the routing edge go to END instead of continuing?

**Options:**
A. After the model returns text with no tool_calls
B. After MAX_AI_CALLS is reached
C. After the model returns text with no tool_calls, OR after MAX_AI_CALLS is reached
D. Only when the user explicitly says "stop"

**Recommendation:** C - The graph ends in two cases: (1) the model gives a final answer (text, no tools), or (2) we've hit the 4-call limit (whether or not the model is done). Both are valid stopping conditions.

[Answer]: C

---

## Question 7: State updates in edges vs nodes
Where should state fields like `steps`, `ai_calls`, and `tokens` be modified?

**Options:**
A. In the routing edge functions - they're more efficient
B. In the node (step) functions - LangGraph only persists changes made in nodes
C. Either place works the same way
D. Use global variables instead of state

**Recommendation:** B - The instructions explicitly warn: "Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes." This is a critical LangGraph concept.

[Answer]: B

---

## Question 8: Conversation structure
How should the conversation list be structured?

**Options:**
A. List of strings (user message, model reply, tool results...)
B. List of `types.Content` objects with role ("user" or "model") and parts
C. Dictionary with "messages" key
D. Plain text concatenated together

**Recommendation:** B - `model_tools.py` shows that `call_model()` expects `contents: list[types.Content]`, and returns a `content` object to append. The initial message is `types.Content(role="user", parts=[types.Part(text=text)])`.

[Answer]: B

---

## Assumptions

Based on the tests and existing code, I'm assuming:

1. **Regex for employee IDs**: The pattern `r'\b[Ee]\d{3}\b'` will match E012, e012, E017, etc. with word boundaries to avoid false matches in words like "Be012".

2. **Guard runs before MCP connection**: The guard doesn't need the MCP session - it's purely a pattern-matching filter that runs before `run_with_mcp()`.

3. **Tool results format**: When calling MCP tools, store results as `{"name": tool_name, "data": result}` to match what `_add_citations()` expects.

4. **Empty reply handling**: If the agent hits MAX_AI_CALLS without a final answer, return `reply=""` and let handler.py substitute `FINANCE_TEAM_REPLY`.

5. **LangGraph compilation**: Use `graph.compile()` to get the runnable, then call it with the initial state.

6. **Tool call errors**: If a tool call raises an exception, store it as the result and pass it to `tool_reply()` which handles both success and error cases.

7. **Step ordering**: Append steps in chronological order as they happen: AI call 1, tool calls, AI call 2, tool calls, etc.

8. **Token accumulation**: Sum `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls.

Please fill in your answers or type "continue" if the recommendations look good.
