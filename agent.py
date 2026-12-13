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


class State(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list  # list of step dicts
    tool_results: list  # list of {"name": str, "data": any}
    reply: str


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
    
    # Get the available tools once
    tools = await list_tools(session)
    
    # Define the model step as a closure with access to tools
    async def model_step(state: State) -> State:
        result = await call_model(state["conversation"], tools)
        
        # Append the model's response to the conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add tokens
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Store the reply if the model provided text
        if result["text"]:
            state["reply"] = result["text"]
        
        # Add the AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        return state
    
    # Define the tool step as a closure with access to session and asker_id
    async def tool_step_node(state: State) -> State:
        # Get tool_calls from the last model response
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        
        for tool_call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)
                calls_and_results.append((tool_call, result))
                seconds = round(time.time() - start, 2)
                state["steps"].append(tool_step(tool_call.name, result, seconds))
                state["tool_results"].append({"name": tool_call.name, "data": result})
            except Exception as e:
                calls_and_results.append((tool_call, e))
                seconds = round(time.time() - start, 2)
                state["steps"].append(tool_step(tool_call.name, e, seconds))
        
        # Build the tool reply message and add it to the conversation
        reply_message = tool_reply(calls_and_results)
        state["conversation"].append(reply_message)
        
        return state
    
    # Define the routing function
    def should_continue(state: State) -> str:
        # Check if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last model response has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
        
        if has_tool_calls:
            return "tool_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add conditional edge from model_step
    graph.add_conditional_edges("model_step", should_continue)
    
    # Add edge from tool_step back to model_step
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": ""
    }
    
    # Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result as a dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
