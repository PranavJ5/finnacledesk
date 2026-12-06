# Module 3b: Code Generation Plan

## Part A: The Guard (guard.py)

### Step 1: Import regex
- [x] Add `import re` at the top of guard.py

**Why:** We need regex to find employee ID patterns in text.

---

### Step 2: Define the employee ID pattern
- [x] Create a regex pattern: `EMPLOYEE_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`

**Why:** This matches E012, e012, E999, etc. with word boundaries to avoid false matches like "Be012".

**Pattern explanation:**
- `\b` = word boundary (so "Be012" won't match)
- `[Ee]` = uppercase or lowercase E
- `\d{3}` = exactly 3 digits
- `\b` = word boundary

---

### Step 3: Extract all employee IDs from text
- [x] Use `EMPLOYEE_ID_PATTERN.findall(text)` to get all matches
- [x] Store in a variable like `found_ids`

**Why:** We need to check each ID mentioned in the message.

---

### Step 4: Get the asker's ID digits for comparison
- [x] Extract the digits from asker_id: `asker_digits = asker_id[1:]` (skip the 'E')
- [x] This gives us "012" from "E012", "017" from "E017", etc.

**Why:** We'll compare digits case-insensitively since the letter E can be uppercase or lowercase.

---

### Step 5: Check each found ID
- [x] Loop through found_ids
- [x] For each ID, extract its digits: `id_digits = found_id[1:].lower()`
- [x] Compare with asker's digits: `asker_digits.lower()`
- [x] If any ID's digits don't match asker's digits, return refusal

**Why:** Case-insensitive comparison catches both E012 and e012. If even one ID is different from the asker's, refuse.

---

### Step 6: Return refusal dict or None
- [x] If a non-matching ID was found, return: 
  ```python
  {
      "title": "Access denied",
      "reason": "You can only view your own information. For other employees' data, contact the Finance team."
  }
  ```
- [x] If no IDs found or all match asker, return `None`

**Why:** The refusal title/reason format matches what handler.py expects. None signals the message is safe to continue.

---

## Part B: The Agent (agent.py)

### Step 7: Import necessary types
- [x] Add imports at the top:
  ```python
  from typing import TypedDict
  from google.genai import types
  from langgraph.graph import StateGraph, END
  from mcp import ClientSession
  from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step
  ```

**Why:** TypedDict for state structure, types for Gemini messages, StateGraph for LangGraph, and all the helper functions from model_tools.

---

### Step 8: Define the State TypedDict
- [x] Create a State class:
  ```python
  class State(TypedDict):
      conversation: list[types.Content]
      reply: str
      steps: list[dict]
      ai_calls: int
      input_tokens: int
      output_tokens: int
      total_tokens: int
      tool_results: list[dict]
  ```

**Why:** This is the state that flows through the graph. All fields that need to accumulate or be returned must be here.

---

### Step 9: Define the model_step function
- [x] Create `async def model_step(state: State) -> State:`
- [x] Get tools: `tools = await list_tools(session)` (session will be in closure)
- [x] Call model: `result = await call_model(state["conversation"], tools)`
- [x] Append model's content to conversation: `state["conversation"].append(result["content"])`
- [x] Increment ai_calls: `state["ai_calls"] += 1`
- [x] Accumulate tokens from result["usage_metadata"]
- [x] Append ai_step to steps: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Store tool_calls temporarily (for routing): `state["tool_calls"] = result["tool_calls"]`
- [x] If result has text, store it: `state["reply"] = result["text"]`
- [x] Return updated state

**Why:** This node does one AI call and updates all relevant state. The tool_calls are stored temporarily for the routing edge to check.

**Note:** Store tool_calls in state just for routing - it's not in the return dict, but that's OK for internal use.

---

### Step 10: Define the tool_step function
- [x] Create `async def tool_step(state: State) -> State:`
- [x] Get the tool_calls from state (stored by model_step)
- [x] For each tool call:
  - Call the tool with timing: `start = time.time(); result = await call_tool(session, call.name, call.args, asker_id); elapsed = time.time() - start`
  - Store result: `{"name": call.name, "data": result}`
  - Append tool_step to steps
- [x] Build tool reply message: `tool_msg = tool_reply(calls_and_results)`
- [x] Append tool_msg to conversation
- [x] Clear tool_calls from state (they've been processed)
- [x] Return updated state

**Why:** This node processes all tool calls, stores results for citations, and adds the tool response to the conversation.

---

### Step 11: Define the routing function
- [x] Create `def should_continue(state: State) -> str:`
- [x] Check if `state.get("tool_calls")` exists and is not empty
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both true, return `"tools"`
- [x] Otherwise, return `END`

**Why:** This edge decides: continue to tools (if requested and under limit) or stop (if got answer or hit limit).

**Critical:** This function only READS state, never modifies it.

---

### Step 12: Build the StateGraph
- [x] Create graph: `graph = StateGraph(State)`
- [x] Add model node: `graph.add_node("model", model_step)`
- [x] Add tools node: `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`

**Why:** This creates the state machine: start at model, route conditionally after model (to tools or end), always return to model after tools.

---

### Step 13: Compile the graph
- [x] Compile: `app = graph.compile()`

**Why:** This creates the runnable application from the graph definition.

---

### Step 14: Set up initial state
- [x] Create initial message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Build initial state dict with all required fields:
  ```python
  initial_state = {
      "conversation": [initial_message],
      "reply": "",
      "steps": [],
      "ai_calls": 0,
      "input_tokens": 0,
      "output_tokens": 0,
      "total_tokens": 0,
      "tool_results": [],
  }
  ```

**Why:** The graph needs a complete state to start with. All fields must be initialized.

---

### Step 15: Run the graph and return results
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return:
  ```python
  return {
      "reply": final_state["reply"],
      "steps": final_state["steps"],
      "ai_calls": final_state["ai_calls"],
      "input_tokens": final_state["input_tokens"],
      "output_tokens": final_state["output_tokens"],
      "total_tokens": final_state["total_tokens"],
      "tool_results": final_state["tool_results"],
  }
  ```

**Why:** This matches the return structure handler.py expects.

---

### Step 16: Handle session and asker_id in closures
- [x] Wrap model_step and tool_step definitions inside answer() so they can access `session` and `asker_id` from the outer scope

**Why:** The step functions need access to the session and asker_id, but LangGraph nodes can only receive state as a parameter. Using closures lets them access these values.

**Pattern:**
```python
async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    # Import time here if needed
    import time
    
    # Define State
    class State(TypedDict):
        ...
    
    # Define steps as nested functions that can access session and asker_id
    async def model_step(state: State) -> State:
        # Can use session and asker_id here
        ...
    
    async def tool_step(state: State) -> State:
        # Can use session and asker_id here
        ...
    
    # Rest of the code...
```

---

## Verification After Coding

After all 16 steps are done:
1. Run `uv run pytest tests/test_module3b.py -v` - should see all 9 tests pass
2. Run the ask.py commands to verify real behavior
3. Run check.py to verify no regressions

## Critical Reminders

**LangGraph Rule:** State changes ONLY in nodes (model_step, tool_step), NEVER in edges (should_continue).

**Async everywhere:** The answer function is async, model_step and tool_step are async, call_model and call_tool are async.

**Session access:** Use closures - define model_step and tool_step inside answer() so they can access the session parameter.

**Tool_calls storage:** Store tool_calls temporarily in state for routing, even though it's not in the final return dict.
