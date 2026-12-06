# Module 3b: Execution Plan

## Overview

This module adds two functions: a guard that blocks cross-employee data access, and an agent that uses LangGraph to coordinate AI-tool interactions. The guard is simple regex matching; the agent is a small state machine with two nodes and routing logic.

## Files to change

### 1. `guard.py`
**What changes:** Fill in the `refusal_for(text, asker_id)` function (currently raises NotImplementedError).

**What it does:**
- Use regex `r'\b[Ee]\d{3}\b'` to find all employee IDs in the text
- Extract the asker's ID digits (e.g., "012" from "E012")
- For each found ID, check if its digits match the asker's (case-insensitive)
- If any ID doesn't match, return `{"title": "...", "reason": "..."}`
- If no IDs found or all match the asker's, return `None`

**Lines:** ~15 lines of code

### 2. `agent.py`
**What changes:** Fill in the `answer(session, text, asker_id)` function (currently raises NotImplementedError).

**What it does:**
- Define a `State` TypedDict with conversation, reply, steps, ai_calls, tokens, tool_results
- Define `model_step(state)`: calls call_model, updates state with result, increments ai_calls
- Define `tool_step(state)`: calls call_tool for each request, updates state with results
- Define `should_continue(state)`: routing function that checks if tools requested and under limit
- Build StateGraph: add nodes, add edges (model→conditional, tools→model), set entry point
- Compile and run the graph with initial state
- Extract and return the final result

**Lines:** ~80 lines of code

## Files that stay unchanged

- `handler.py` (already calls guard and agent correctly)
- `mcp_runtime.py` (MCP connection management)
- `model_tools.py` (helper functions for model and tool calls)
- `tests/test_module3b.py` (locked test file)
- `main.py`, `gemini_client.py`, `check.py` (desk infrastructure)
- `finnacle_mcp_server/server.py` (MCP tools from Module 3a)
- `pyproject.toml` (langgraph 1.2.16 is already pinned)
- All data files (employees.csv, expense_claims.csv)

## Tests to run

### During development:
1. `uv run pytest tests/test_module3b.py -v` - catch issues early
2. `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` - test guard in isolation
3. `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` - test agent in isolation

### Final verification:
1. `uv run pytest tests/test_module3b.py` - all 9 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 (search_handbook tool)
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 (get_my_expense_claims tool)
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - all 8 checks must pass

## What we will NOT do

- **No conversation memory across messages**. Each message is independent. The full build adds memory; we don't.
- **No questions back to the user**. If the agent can't answer, it says "contact the Finance team" and stops.
- **No YAML allow-list**. The full build has a file that lists allowed question types; we don't need that here.
- **No prompt engineering beyond what's in model_tools.py**. The system instruction is already written.
- **No custom error handling beyond what's given**. If a tool fails, the error is passed to tool_reply() which handles it.
- **No optimization**. The agent calls the model even if the same question was just asked; caching is not in scope.
- **No streaming**. Each AI call completes fully before continuing.

## Implementation order

1. **Guard first** (~10 minutes):
   - Implement regex matching
   - Implement ID comparison logic
   - Test with guard-specific tests

2. **Agent structure** (~20 minutes):
   - Define State TypedDict
   - Create model_step and tool_step functions
   - Build StateGraph skeleton

3. **Agent logic** (~20 minutes):
   - Fill in model_step details (call_model, update conversation, track tokens)
   - Fill in tool_step details (call each tool, build tool_reply)
   - Implement routing logic (should_continue function)

4. **Integration testing** (~10 minutes):
   - Run all tests
   - Test through ask.py with real examples
   - Run check.py

Total estimated time: 60 minutes of focused work.

## Key LangGraph patterns

**Pattern 1: State updates in nodes only**
```python
def model_step(state: State) -> State:
    # Update state here - LangGraph persists these changes
    state["ai_calls"] += 1
    return state
```

**Pattern 2: Edges only route**
```python
def should_continue(state: State) -> str:
    # Read state, return destination - don't modify state
    if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END
```

**Pattern 3: Conditional edges**
```python
graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
```

## Estimated scope

This is one unit of work:
- Two small functions (~95 lines total)
- Straightforward logic (regex, state machine)
- Well-defined by tests
- No external dependencies beyond what's given
