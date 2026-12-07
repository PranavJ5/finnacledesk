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
Module 6:
The handler blocks bad requests before they reach the AI (like asking about someone else's claims). The agent only answers questions - it doesn't decide on receipts. The receipt flow has its own rules engine so decisions are consistent, not based on how the AI feels today.

1. We have divided the project into diffrent parts, where the chat page takes the users message, the server handle it, and the AI agent uses tools like handbook search to find the right information. This makes the system easier to mnage and understand -- 1b
Module 6:
The project has separate parts for the UI, server, handler, AI agent and tools. Each part has its own responsibility, which makes the system easier to manage and secure. The handler blocks unauthorized requests, the agent handles questions, and the receipt flow uses fixed Python rules to make consistent decisions. I kept them separate because answering questions needs AI flexibility, while approving receipts needs strict rule checking.

2. We do not fully trust the AI, we verify its answer with the actual search results, check the rule ID and remove any rule ID that was not found in our data
Module 6:
 I added two evaluation cases: one for a normal receipt and another to test prompt injection. All 14 eval cases passed with a 0% hallucination rate, so we know the system is behaving as expected.

3. 

Module 3a: The agent cannot call the get_claims tool without an employe ID. This is enforced by the tool schema itself the employee_id parameter is required, so the model cannot invoke the tool without it.

Module 3b: The agent canot answer questions about claims. This is enforced by checking the users question before any AI call, if it matches claim patterns (regex for "claim", "expense", "EXP"), the system refuses immediately with a canned msg, never sending the question to the model.

Module 4: The agent cannot decide whether a claim is approvd, refused, or sended to a manager. This is enforced by implementing the decsion logic in pure Python code (decide_claim() in claim_rules.py), which the AI never sees or controls. The model only reads the receipt, code makes the decision.

Module 5:
The agent isn't involved in manager decisions at all—this is a human-only process. The manager clicks a link, sees a confirm page, and presses a button.

4. We retry the API call up to three times with incrasing wait times, and if it still fails, we show a proper apology instead of crashing the application.

5. We send only made up or synthetic data to the model, keep API keys safely in the .env file and never take the employes identity directly from the users message

6.
Module 2: The handbook index uses a dict mapping keywords to passage IDs. This allows O(1) lookup of relvant passages when searching for policy rules, making the retrival fast even with many policis.

Module 3b: Duplicate detection uses a set of (normalized_vendor, expense_date) tuples built once from earlier claims. Normalzation (lowercase, collapsed spaces) ensures "CAFE AROMA" matches "Cafe Aroma". Set membershp check is O(1), so checking for duplcates is constant time regardless of how many claims an employe has filed.

Module 4: Same as 3b—the duplicate check in decide_claim() builds the set once (O(n) where n = number of earlier claims), then each lookup is O(1). This is efficient and scales well.
Module 5:
HMAC-SHA256 (cryptographic hash) - We use this for signing approval links. It's a keyed hash function, meaning you need the secret key to create or verify a signature. Without the key, an attacker can't forge a valid link or modify an existing one (like changing "approve" to "reject"). We chose HMAC-SHA256 because it's standard, secure, and Python's hmac module makes it easy to use safely.


7.
Modules 1-4: Each reply shows tokens and seconds at the bottom ("1,243 tokens, 2.1 seconds"). LangSmith traces show the exact cost per call. For example, a simple policy question in Module 2 costs 0.001 dollar and takes 1-2 seconds.

Module 3b: Answerng a claims question requires two or three AI calls, one to decide if its refusable (which we skip by using regex), one to call get_claims, and one to format the answer. The eval report would show total cost $0.003-0.005 per claims question and latency of 3-5 seconds for the full round trip.
Module 6:
According to my eval report, the total cost for 14 cases was just $0.009, around $0.0006 per answer. The median response time was 3.73 seconds, so it's quite affordable and reasonably fast.


8. 
Module 1: Given the FastAPI app and CSV data; built the /api/employees endpoint
Module 2: Given the handbook markdown; built the keyword index and /api/search endpoint
Module 3a: Given the LangSmith setup; built the get_claims tool and agent integration
Module 3b: Given the claims database; built the refusal check (regex before AI call)
Module 4: Given the test suite and claim_decision.py; built decide_claim() with the three rules
Module 5: How I worked:

I followed the G.U.I.D.E. classroom workflow:

Discover: Asked you 6 verification questions about edge cases (you chose option A for all), wrote requirements (goal, 4 functional requirements, 3 guardrails with enforcement details), wrote the execution plan
Build: Wrote a code generation plan with checkboxes, implemented the functions step by step, ran tests
Deploy: Verified all tests passed, checked for leaked keys, committed clean

Module 6:
I added two test cases in scenarios.yaml—one for a normal receipt and one for a receipt containing a hidden instruction. I followed the existing format with Kiro's help, ran the tests successfully, and committed the changes as Module 6-evals in CI.