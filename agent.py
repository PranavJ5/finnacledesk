"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Step 8: Define State TypedDict
    class State(TypedDict):
        conversation: list[types.Content]
        reply: str
        steps: list[dict]
        ai_calls: int
        input_tokens: int
        output_tokens: int
        total_tokens: int
        tool_results: list[dict]
        tool_calls: list  # Temporary storage for routing
    
    # Step 9: Define model_step function (nested to access session)
    async def model_step(state: State) -> State:
        """Call the model and update state with its response."""
        # Get available tools
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], tools)
        
        # Append model's content to conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call count
        state["ai_calls"] += 1
        
        # Accumulate tokens
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Append AI step to steps list
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Store tool calls for routing
        state["tool_calls"] = result["tool_calls"]
        
        # If model provided text, store it as reply
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    # Step 10: Define tool_step function (nested to access session and asker_id)
    async def tools_node(state: State, config=None, **kwargs) -> State:
        """Execute requested tools and update state with results."""
        tool_calls = state["tool_calls"]
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                # Call the tool
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                # Store error as result
                result = e
            
            elapsed = time.time() - start
            
            # Store for tool_reply
            calls_and_results.append((call, result))
            
            # Store for citations (only if not an error)
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": call.name, "data": result})
            
            # Append tool step to steps list
            state["steps"].append(tool_step(call.name, result, elapsed))
        
        # Build tool reply message and append to conversation
        tool_msg = tool_reply(calls_and_results)
        state["conversation"].append(tool_msg)
        
        # Clear tool_calls (they've been processed)
        state["tool_calls"] = []
        
        return state
    
    # Step 11: Define routing function
    def should_continue(state: State) -> str:
        """Decide whether to continue to tools or end."""
        # Check if tools were requested and we're under the limit
        if state.get("tool_calls") and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Step 12: Build the StateGraph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Step 13: Compile the graph
    app = graph.compile()
    
    # Step 14: Set up initial state
    initial_message = types.Content(role="user", parts=[types.Part(text=text)])
    initial_state = {
        "conversation": [initial_message],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Step 15: Run the graph and return results
    final_state = await app.ainvoke(initial_state)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
