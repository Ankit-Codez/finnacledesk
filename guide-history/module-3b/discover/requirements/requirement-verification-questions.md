# Requirement verification questions: Module 3b

## 1. Staff ID matching pattern
When the guard checks for another employee's staff ID, should it only match the pattern E followed by exactly 3 digits (E012, e012), or should it also catch variations like E12 (2 digits), E0012 (4 digits), or E12345 (5+ digits)?

Options:
A. Match only E followed by exactly 3 digits (E012, e012) *(recommended)*  
B. Match E followed by any number of digits  
C. Match E followed by 2 or more digits  
D. Other (please describe)

**Why I recommend A:** The task examples show E012, e012, E013, E017 (all 3 digits), and the existing employee data likely follows this pattern. Matching only 3 digits avoids false positives.

[Answer]:A

---

## 2. Multiple staff IDs in one message
If a message contains both the asker's own ID and another employee's ID (for example "Compare my claims E017 with E012's claims"), should it be refused?

Options:
A. Refuse if any other employee's ID appears, even if the asker's own ID is also there *(recommended)*  
B. Allow if the asker's own ID is present, regardless of other IDs  
C. Only refuse if another ID appears without the asker's ID  
D. Other (please describe)

**Why I recommend A:** The guardrail is about preventing questions about other employees. If another ID is present, the question is about them, so it should be refused.

[Answer]:A

---

## 3. Agent loop termination
When the agent reaches MAX_AI_CALLS (4 AI calls), should it:

Options:
A. Stop immediately after the 4th AI call, returning whatever text the model provided (even if empty) *(recommended)*  
B. Stop before making the 4th call if the 3rd call requested more tools  
C. Allow one more tool call after the 4th AI call if tools were requested  
D. Other (please describe)

**Why I recommend A:** The guardrail is "at most 4 AI calls," so we count AI calls, not tool calls. If the 4th call asks for tools, we've hit the limit and must stop.

[Answer]:A

---

## 4. LangGraph state structure
What should the state TypedDict contain? The agent needs to track the conversation, AI calls, tokens, steps, and tool results.

Options:
A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), tokens tracking (input/output/total), and final reply (str) *(recommended)*  
B. Only conversation and ai_calls, computing everything else at the end  
C. Add a "stop_reason" field to explain why the agent ended  
D. Other (please describe)

**Why I recommend A:** This captures everything the return dict needs: reply, steps, ai_calls, tokens, and tool_results. Building it incrementally in the nodes is clearer than computing at the end.

[Answer]:A

---

## 5. Tool call error handling
If a tool call fails (for example, the MCP server returns an error), should the agent:

Options:
A. Pass the error back to the model so it can try a different tool or explain the problem *(recommended)*  
B. Stop immediately and return an error to the user  
C. Retry the same tool call once  
D. Other (please describe)

**Why I recommend A:** The model can recover from a tool failure by trying something else or telling the user. The given `tool_reply()` already handles errors by wrapping them in `{"error": str(result)}`.

[Answer]:A

---

## 6. Edge routing condition
The routing edge should send the work back to the model after tool calls, or end if the model gave a final answer or hit the limit. Should "final answer" mean:

Options:
A. The model's response has text and no tool_calls *(recommended)*  
B. The model's response has any text, even if it also asked for tools  
C. The model explicitly says it's done (check for a signal in the response)  
D. Other (please describe)

**Why I recommend A:** When the model returns text without tool_calls, it's giving its final answer. If it asks for tools, we continue even if it also included some text.

[Answer]:A

---

## Assumptions

1. **Case-insensitive matching:** The guard will match staff IDs in both upper and lower case (E012, e012, E017, e017).

2. **Staff ID format:** Employee IDs in the system follow the pattern E + exactly 3 digits, based on the examples in the tests and task.

3. **No conversation history:** This module doesn't implement conversation memory (the task says that's in the full build only), so each message is independent.

4. **All tools available:** The agent will offer all tools from `list_tools(session)` to the model in every AI call.

5. **Steps append in order:** Each node appends its step immediately after completing its work, so the final steps list is in chronological order.

6. **LangGraph version 1.2.16:** We use the pinned version, which supports StateGraph, nodes, edges, and conditional edges as documented for that version.

