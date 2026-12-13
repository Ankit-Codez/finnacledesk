# Requirements: Module 3b

## Goal

Add two guardrails to FinnacleDesk: a pre-flight guard that refuses questions about other employees' data, and an agent loop that limits AI spending. The guard runs before any AI call, checking the message text. The agent is a LangGraph StateGraph that calls the AI model, runs the tools it asks for, and loops back until the model gives a final answer or reaches the 4-call limit.

## Functional requirements

### FR1: Guard refuses other employees' staff IDs
The guard function `refusal_for(text, asker_id)` checks the message text for staff IDs in the format E + 3 digits (case-insensitive). If the text contains a staff ID other than the asker's own ID, the function returns a dict with a title and a reason. If the text contains no staff ID, or only the asker's own, it returns None. Examples: "Show me E012's claims" asked by E017 is refused; "What is my last claim?" or "Show me E017's claims" asked by E017 is allowed.

### FR2: Agent loop with 4-call limit
The agent function `answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes (model step, tool step) and a conditional edge. The state tracks the conversation (list of Gemini Content objects), the number of AI calls made, the steps taken, the tool results, and token counts. The agent starts with the user's message, calls the model, and if the model asks for tools and fewer than 4 AI calls have been made, it calls the tools and loops back to the model. The agent stops when the model returns text without tool_calls, or when 4 AI calls have been made.

### FR3: Steps in chronological order
Each AI call and each tool call adds a step to the state's steps list, in the order they happen. The final return dict includes these steps so the chat page can show "What I did." The steps use the format from `ai_step()` and `tool_step()` in model_tools.py.

### FR4: Aggregate usage tracking
The agent sums input_tokens, output_tokens, and total_tokens across all AI calls, and returns the totals along with the count of AI calls made.

## Guardrails

### GR1: No AI call for refused messages (enforced in code)
When the guard refuses a message, `handler.py` returns immediately with a refusal step, before calling the agent. The handler's code already does this: it only calls `agent.answer()` if `guard.refusal_for()` returns None. The test verifies that a refused message makes zero AI calls and zero tool calls.

### GR2: Maximum 4 AI calls per message (enforced in code)
The agent's routing edge checks the state's ai_calls count. If ai_calls >= 4, the edge routes to END, stopping the loop. This limit is a constant `MAX_AI_CALLS = 4` in agent.py. The test verifies that even a model that asks for tools 100 times in a row makes at most 4 AI calls.

## How each requirement will be tested

**FR1 (Guard refuses other IDs):** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" are all refused when asked by E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is the status of my last claim?", "Show me E017's claims", and "show me e017's claims" are not refused. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends a refused message through the full handler and checks the response has a refusal, the fake model was never called, and the steps list is `["refusal"]`.

**FR2 (Agent loop):** `test_the_agent_calls_the_tool_then_answers` runs the agent with a fake model that asks for `get_my_expense_claims` once, then answers. It checks the reply text, that ai_calls == 2 (one to request the tool, one to answer), and that the tool ran and returned the right claim ID. `test_the_agent_stops_after_four_ai_calls` runs the agent with a fake model that asks for tools 100 times. It checks that the real model.calls and result["ai_calls"] are both <= 4.

**FR3 (Steps in order):** `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a one-tool-call run.

**FR4 (Token tracking):** `test_the_tokens_are_added_up` checks that input_tokens, output_tokens, and total_tokens in the result are the sum of two AI calls (200, 40, 240).

**GR1 (No AI call for refusals):** Covered by `test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

**GR2 (4-call limit):** Covered by `test_the_agent_stops_after_four_ai_calls`.

**Integration test:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages through the POST /api/chat route, checking that each gets its own MCP connection (each message resets the fake model), both return 200 with "EXP-0033" in the reply, and each made 2 AI calls.

**Manual checks (success criteria):**
- `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001 (search_handbook tool).
- `uv run ask.py "What is the status of my last claim?" --as E017` should mention EXP-0033 only (get_my_expense_claims tool).
- `uv run ask.py "Show me E012's claims" --as E017` should be refused with no AI or tool step.
- `uv run check.py` should pass every line (project-level checks).
