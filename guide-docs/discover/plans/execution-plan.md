# Execution plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in the `refusal_for(text, asker_id)` function. Use a regex to find all staff IDs in the text (pattern: E or e, followed by exactly 3 digits). Convert the asker_id to uppercase for comparison. If any found ID (uppercased) differs from the asker's ID, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`. Otherwise return None.

### 2. `agent.py`
Fill in the `answer(session, text, asker_id)` function:

- Define a `State` TypedDict with: conversation (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), steps (list), tool_results (list), reply (str).

- Create a `StateGraph(State)` with two nodes: `model_step` and `tool_step`.

- **model_step:** Call `list_tools(session)` to get the available tools. Call `call_model(state["conversation"], tools)`. Append the returned content to the conversation. Increment ai_calls. Add the tokens to the state's totals. If the result has text, store it in state["reply"]. Append `ai_step(ai_calls, result)` to the steps. Return the updated state.

- **tool_step:** For each tool_call in the last model response, call `call_tool(session, name, args, asker_id)` and collect the results. Append `tool_step(name, result, seconds)` to the steps for each call. Append tool results to state["tool_results"]. Build the tool_reply message and append it to the conversation. Return the updated state.

- **Routing edge from model_step:** A conditional edge that checks: if ai_calls >= MAX_AI_CALLS, route to END; else if the last model response has tool_calls, route to tool_step; else route to END.

- **Edge from tool_step:** Always routes back to model_step.

- Set the entry point to model_step. Compile the graph and invoke it with the initial state (conversation starts with the user's message, all counters at zero). Return the final state as a dict with reply, steps, ai_calls, tokens, and tool_results.

## Tests to write

No new tests. The locked tests in `tests/test_module3b.py` cover all requirements. I may add an extra test in a new file if I want to verify something the locked tests don't check, but the module is complete when the locked tests pass.

## What I will not do

- **Conversation memory:** The agent doesn't track history across messages. Each message is independent (the full build adds this).
- **Questions back to the user:** The agent doesn't ask clarifying questions; it answers from the tools or says it can't answer.
- **YAML allow-list:** The guard doesn't load a configuration file of allowed employee pairs; it only checks that the asker is asking about themselves.
- **Retry logic:** If a tool fails, the error is passed to the model; the agent doesn't retry the same tool call.
- **Custom stop reasons:** The agent doesn't track why it stopped (hit limit vs. final answer); the steps list shows what happened.
