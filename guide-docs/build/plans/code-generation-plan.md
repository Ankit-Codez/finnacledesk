# Code generation plan: Module 3b

## Step 1: Implement the guard function in guard.py
- [x] Import `re` at the top of the file
- [x] Write a regex pattern to match E or e followed by exactly 3 digits: `r'\b[Ee]\d{3}\b'`
- [x] In `refusal_for()`, use `re.findall()` to find all staff IDs in the text
- [x] Convert each found ID to uppercase and the asker_id to uppercase for comparison
- [x] If any found ID != asker_id (uppercased), return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- [x] Otherwise return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4`

## Step 3: Define the State TypedDict in agent.py
- [x] Create `class State(TypedDict)` with fields:
  - `conversation`: list (will hold types.Content objects)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `steps`: list (will hold step dicts)
  - `tool_results`: list (will hold tool result dicts)
  - `reply`: str

## Step 4: Implement the model_step function
- [x] Define `async def model_step(state: State) -> State`
- [x] Call `await list_tools(session)` to get available tools (session needs to be accessible)
- [x] Call `await call_model(state["conversation"], tools)` and store the result
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]` tokens to state's input_tokens, output_tokens, total_tokens
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Return the state

## Step 5: Implement the tool_step function
- [x] Define `async def tool_step(state: State) -> State`
- [x] Get the last message from `state["conversation"]` (it's the model's response with tool_calls)
- [x] Extract tool_calls from the last message's parts
- [x] For each tool_call, use `await call_tool(session, tool_call.name, tool_call.args, asker_id)` with error handling
- [x] Record the start and end time for each tool call to calculate seconds
- [x] Append `tool_step(tool_call.name, result_or_error, seconds)` to `state["steps"]`
- [x] For successful calls, append `{"name": tool_call.name, "data": result}` to `state["tool_results"]`
- [x] Build the tool_reply message from the calls_and_results list
- [x] Append the tool_reply to `state["conversation"]`
- [x] Return the state

## Step 6: Implement the routing function
- [x] Define `def should_continue(state: State) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last model response from `state["conversation"]` (find the last message with role="model")
- [x] Check if any part has a function_call
- [x] If tool_calls exist, return `"tool_step"`, otherwise return `END`

## Step 7: Build and compile the StateGraph
- [x] In the `answer()` function, create closures or nested functions for model_step and tool_step that have access to `session` and `asker_id`
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step_closure)` and `graph.add_node("tool_step", tool_step_closure)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`

## Step 8: Initialize state and invoke the graph
- [x] Create initial state dict with:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - All counters (ai_calls, tokens) at 0
  - Empty lists for steps and tool_results
  - Empty string for reply
- [x] Call `await app.ainvoke(initial_state)`
- [x] Extract final state and return as dict with keys: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 9: Run the locked tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Check that all tests pass
- [x] If any fail, debug and fix the implementation

## Step 10: Run the manual success criteria checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and verify all checks pass
