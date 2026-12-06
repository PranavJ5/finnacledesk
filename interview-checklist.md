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

1. We divided the system into smaller components so that each part has a clear responsbility, and making it easier to maintain. we also debug and improve without adding unncessary complexity --1a

1. We have divided the project into diffrent parts, where the chat page takes the users message, the server handle it, and the AI agent uses tools like handbook search to find the right information. This makes the system easier to mnage and understand -- 1b

2. We do not fully trust the AI, we verify its answer with the actual search results, check the rule ID and remove any rule ID that was not found in our data

3. The agent cannot directly approve claims or choose an employee ID, and we enforce this through restrcted tools, validation checks, call limits and mandatry manager approval --3a

3. The agent cannot access another employes claims or decide whose data to fetch because it automatcally gets the employes identity from the system. We have also added restrctions and manager approval so the AI cannot make sensitive decsions on its own. --3b

4. We retry the API call up to three times with incrasing wait times, and if it still fails, we show a proper apology instead of crashing the application.

5. We send only made up or synthetic data to the model, keep API keys safely in the .env file and never take the employes identity directly from the users message

6. We use structurd data and search based retrieval to find relevant company rules, along with validation and decision logic to make sure the agent follows the correct workflow

6. We use vector search to find relvant finance rules based on the meaning of the users question, rather than just matching exact word. We also filter employe claims using their ID from the system and sort them by date so the latest claim appars first --3b

7. We track token usage, response time and API cost through LangSmith, and Module 3b may require multiple AI calls because it performs separate reaso\ning and verifcation steps

8. We built the project modulewise , used Git to track our progress, Kiro to assist with develpment, and tested its suggstions before deciding what to implement

8. I worked on building FinacleDesk module by module, adding feature like handbook search, employee claim retrieval and AI agent functonality. I used Kiro to help with devlopment, Git to track changes, and tested everythng to make sure it worked correctly.