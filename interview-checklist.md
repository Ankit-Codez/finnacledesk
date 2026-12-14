# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.
Module 1 - We made a gemini API call function which retries 3 times at exponential delays if there is an error.
Module 3a - We made a MCP server for the appplication which allows it to make use of tools. We have used 2 tools in this module such as search tool which retrieves company policies and the claim tool retrieves employee specific claims.
Module 3b - We implemented gaurdrails to ensure the user cannot access another employees information and langraph to ensure that it does not lead to unlimited AI calls.
Module 6 - We used a file to store test cases, replay mode to reuse recorded LLM responses and Github actions to run tests automatically.
2.
Module 2 - The AI's answer is right because it only cites the given sources which is the handbook. The AI also quotes the rule it has referred which shows the source of the information it is stating.
Module 6 - We use test cases and check if normal receipts are approved automatically and if changing the policy limit the evaluation catches the error.
3.
Module 3a -  The agent is not allowed to access another employee's claims and is enforced through code. The tool can only access the current user's data and is ensured by passing it internally and cannot be accessed by the LLM.
Module 3b - The agent does not allow the user to access another employee's information or make unlimited AI calls. A security check rejects the question before it reaches the LLM.
Module 4 - The agent is not allowed to make a decision on its own. Instead it uses the business rules to decide wether a claim should be accepted, rejected or be forwarded to the manager. The decision does not depend only on the model.
Module 5 - The agent is not allowed to approve or reject claims on its own. The final decision must be made by the manager and its status cannot be changed through the same link.
4.
Module 1 - The function retries 3 times each with more delay in between attempts. This uses exponential backoff giving time for the system to recover.
5.
Module 1 - Only synthetic data and prompts are sent to the function which calls the gemini API. The API keys are never sent and stored in .env
Module 3a - The model receives the user's question, relevant company policies and only the current authorized user's claim information. Synthetic data is used for this.
6.
Module 2 - We used the vector database to break down to convert the question to a vector and then find the k closest rules. The AI then selects any relevant rules based on the questions.
Module 3b - We used the graph data structure and mapped the states to nodes and then edges determnine the steps the model can take. We used it to prevent unlimited calls.
Module 4 - We use a set for quick lookup to check for duplicate bills. We also used a decision table to store the business rules.
Module 5 - We use a state machine to manage the claim status. A claim is in the waiting state and can move only to accepted or rejected state. We also use a database to ensure claims are processed once.
7.
Module 1 - It takes 0.5 to 1.5 seconds for each prompt and takes about 50 to 100 tokens depending on the prompt. It takes more time and tokens in case of failure. 
Module 2 - The answer does not take much time or tokens since we limit the prompt to a maximum of 5 rules instead of using all the rules.
Module 3a - The tests were passed in 18.59s and we are able to reduce the number of calls and tokens used by only sending the valid, necessary information to the model.
Module 3b - It uses 2 or 3 AI calls and a maximum of 4 calls to select tools and process the tool's result the limit helps reduce AI cost.
Module 4 - Claim validation is performed using normal python code instead of asking the llm. This helps reduce the cost of tokens.
Module 6 - Latency median is 3.73s per case over the 12 cases. Cost 16 AI calls, 16752 input and 1598 output tokens in total.
8.
Module 1 - In this module we only made changes to one function. This function handles the gemini API call and we also implemented some feature such as exponential delayed retrial to ensure load is not increasing on the model and also wait for sufficient time for it to recover.
Module 2 - We implemented 3 functions one to break the handbook into rules and search function to find the 5 most relevant rules. The gemini AO filters the reply to find the most relevant and valid rules.
Module 3a - In this module we implemented a claims tool that allows AI to retrieve employee specific claims securely. We ensured that the emplyee ID is controlled by the application itself.
Module 3b - In this module we implemented lang-graph agent that connects the llm with the tools. We added gaurdrails to ensure there is no unlimited ai calls and to prevent unauthorized access.
Module 4 - We implemented a rule based claim validation system that checks claims against company policies and detect duplicate claims.  
Module 5 - We implemented a human in the loop to ensure that the manager can make the final decision. We also added security checks to ensure we can prevent fraud.
Module 6 - We added two evaluation cases for normal and suspicious receipts. We used the existing evaluation system and Github actions to run tests automatically.