# FinnacleDesk

An AI-powered employee service desk for FinWorks Finance, built with FastAPI and Google Gemini. FinnacleDesk helps employees with finance policy questions, receipt submissions, and approval workflows.

## Overview

FinnacleDesk is an intelligent service desk that:

- **Answers Finance Policy Questions** - Retrieves verified answers from the FinWorks Finance handbook with citations
- **Processes Receipt Submissions** - Guides employees through receipt upload and claim submission
- **Automates Approvals** - Applies business rules to auto-approve eligible claims or route them to managers
- **Tracks Claims** - Maintains a complete record of all submitted claims
- **Guards Against Attacks** - Detects and blocks prompt injection attempts in receipts
- **Integrates with MCP Tools** - Uses Model Context Protocol for approvals and links data

## Features

### Core Capabilities

- **Semantic Handbook Search** - Vector-based retrieval with ChromaDB and Gemini embeddings
- **Receipt OCR** - Extracts text from receipt images using Gemini Vision API
- **Business Rules Engine** - Automated decision-making based on amount, date, and employee role
- **Approval Workflow** - Manager review interface at `/approvals` with decision tracking
- **Multi-turn Conversations** - Maintains context across employee interactions
- **LangSmith Integration** - Full tracing and observability for every conversation

### Security & Quality

- **Prompt Injection Defense** - Detects hidden instructions in receipts and routes to human review
- **Environment-based Date Control** - Uses `APP_NOW` for consistent date logic across all rules
- **Comprehensive Test Suite** - 100% coverage with unit tests, integration tests, and evals
- **Replay Mode Testing** - CI-friendly evals with recorded API responses
- **API Key Safety** - Pre-commit checks prevent accidental key exposure

## Technology Stack

- **Framework**: FastAPI (async web server)
- **AI Model**: Google Gemini 2.0 Flash Experimental (via google-genai SDK)
- **Vector Database**: ChromaDB 1.5.9
- **Observability**: LangSmith
- **Orchestration**: LangGraph 1.2.16 (agentic workflow)
- **MCP**: Model Context Protocol 1.30.0
- **Testing**: Pytest 9.2.0 with coverage
- **Package Manager**: uv

## Project Structure

```
FinnacleDesk/
├── main.py                 # FastAPI application entry point
├── handler.py              # Main conversation handler
├── agent.py                # LangGraph agent with tool routing
├── gemini_client.py        # Gemini API client wrapper
├── handbook_search.py      # Vector search and citation logic
├── receipt_flow.py         # Receipt submission state machine
├── receipt_reader.py       # OCR extraction from images
├── claim_decision.py       # Business rules decision engine
├── claim_rules.py          # Rule definitions (AUTO-001, etc.)
├── claims_store.py         # In-memory claim storage
├── guard.py                # Prompt injection detection
├── approval_pages.py       # Manager approval UI routes
├── approvals.py            # Approval MCP server
├── links.py                # Links MCP server
├── model_tools.py          # Tool definitions for agent
├── model_mode.py           # MODEL_MODE switching (live/replay)
├── mcp_runtime.py          # MCP server lifecycle management
├── app_now.py              # APP_NOW date handling
│
├── ui/                     # Web interface (HTML/CSS/JS)
│   ├── index.html          # Main chat page
│   └── approvals.html      # Manager approval dashboard
│
├── handbook/               # FinWorks Finance handbook
│   └── finance-policy.md   # Downloaded policy document
│
├── chroma_data/            # ChromaDB vector index
├── receipts/               # Uploaded receipt images
├── data/                   # Employee and business data
│   ├── employees.csv       # Employee records
│   └── managers.csv        # Manager relationships
│
├── tests/                  # Test suite
│   ├── test_module*.py     # Module-specific tests
│   ├── test_given_*.py     # Integration tests
│   └── conftest.py         # Pytest fixtures
│
├── evals/                  # Evaluation scenarios
│   ├── scenarios.yaml      # Test cases with expectations
│   ├── recordings/         # Recorded Gemini responses
│   └── test_evals.py       # Eval runner
│
├── finnacle_mcp_server/    # MCP server implementations
│   ├── approvals.py        # Approval tools
│   └── links.py            # Employee/manager link tools
│
├── guide-docs/             # G.U.I.D.E. development artifacts
│   ├── audit.md            # Complete development log
│   ├── guide-state.md      # Current module state
│   ├── discover/           # Requirements and plans
│   └── build/              # Code generation plans
│
├── checklists/             # Module completion checklists
├── labs/                   # Student exercises
├── .env                    # Environment configuration (not in git)
├── .env.example            # Example configuration
├── pyproject.toml          # Python project definition
└── README.md               # This file
```

## Setup

### Prerequisites

- **Python 3.12 or higher**
- **uv** package manager - [Install from docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/)
- **Google Gemini API Key** - [Get one at aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
- **LangSmith API Key** - [Get one at smith.langchain.com/settings](https://smith.langchain.com/settings)

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd FinnacleDesk
```

2. **Create environment configuration**

```bash
cp .env.example .env
```

3. **Configure API keys**

Edit `.env` and add your keys:

```env
GEMINI_API_KEY=your_gemini_key_here
LANGSMITH_API_KEY=your_langsmith_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
APP_NOW=2026-12-09T14:45:00+05:30
```

4. **Install dependencies**

```bash
uv sync
```

5. **Build the handbook index**

```bash
uv run build_index.py
```

This downloads the FinWorks Finance handbook, splits it into rules, generates embeddings, and stores them in ChromaDB.

6. **Verify setup**

```bash
uv run check.py
```

You should see "PASS" for all checks.

## Running FinnacleDesk

### Start the Server

```bash
uv run main.py
```

The server starts on `http://127.0.0.1:8000`

### Web Interface

Open your browser to:

- **Chat Interface**: http://127.0.0.1:8000
- **Approval Dashboard**: http://127.0.0.1:8000/approvals

### Command Line Interface

Ask a question:

```bash
uv run ask.py "What is my meal limit?" --as E012
```

Continue a conversation:

```bash
uv run ask.py "What about travel expenses?" --as E012 --continue
```

## Testing

### Run All Tests

```bash
uv run pytest
```

### Run Module-Specific Tests

```bash
uv run pytest tests/test_module4.py
```

### Run With Coverage

```bash
uv run pytest --cov
```

### Run Evaluations

Evals test the desk against recorded scenarios in replay mode (no API calls):

```bash
MODEL_MODE=replay uv run pytest evals
```

### Run Full Test Suite

```bash
uv run run_full_suite.py
```

This runs unit tests, integration tests, and evals in sequence.

## Usage Examples

### Asking a Handbook Question

**Employee**: "What is the maximum amount for a meal expense?"

**FinnacleDesk**: "According to rule FIN-001, the maximum amount for a meal expense is ₹1500."

*Citations: FIN-001 from the handbook*

### Submitting a Receipt

**Employee**: "I need to submit a meal receipt"

**FinnacleDesk**: "I can help you submit your meal receipt. Please upload the receipt image..."

*Employee uploads receipt*

**FinnacleDesk**: "I see a meal receipt for ₹1200 from 2026-12-05. The description says 'Team lunch'. Is this correct?"

**Employee**: "yes"

**FinnacleDesk**: "Your claim has been automatically approved under rule AUTO-001 (small amount)! Claim ID: CLM-20261209-01"

### Manager Approvals

Managers visit `/approvals` to see pending claims. They can:

- View receipt image and extracted details
- See which rule requires their review
- Approve or deny the claim
- Track decision history

## Business Rules

FinnacleDesk applies the following automatic approval rules:

| Rule ID | Description | Criteria |
|---------|-------------|----------|
| AUTO-001 | Small amount | Receipt ≤ ₹200 and within 7 days |
| AUTO-002 | Manager's small | Manager receipt ≤ ₹200 (any date) |
| AUTO-003 | Manager's fresh | Manager receipt ≤ ₹2000 and within 7 days |

If no auto-approval rule matches, the claim goes to manager review.

## Architecture

### Conversation Flow

1. **User Message** → `handler.py` → stores message, calls agent
2. **Agent** (`agent.py`) → LangGraph decides: handbook search, receipt flow, or direct answer
3. **Tools** → Handbook search, receipt reader, claim decision, MCP tools
4. **Response** → Answer + citations + steps + usage

### Receipt Submission Flow

1. **Employee** says "submit receipt" → `receipt_flow.py` → state: `awaiting_upload`
2. **Employee** uploads image → `receipt_reader.py` extracts text
3. **Guard** (`guard.py`) scans for prompt injection
4. **Desk** shows extracted details → asks for confirmation
5. **Employee** confirms → `claim_decision.py` applies rules
6. **Result**: Auto-approved OR sent to manager

### MCP Integration

FinnacleDesk runs two MCP servers:

- **Approvals Server** (`approvals.py`) - Tools: `get_pending_approvals`, `decide_approval`
- **Links Server** (`links.py`) - Tools: `get_employee_data`, `get_manager_of`

The agent uses these tools when needed (e.g., "what approvals are pending?" triggers the approvals tool).

## Development

### Project Workflow

This project follows the **G.U.I.D.E. AI-SDP** (Goals, Understanding, Integrate, Deliver, Evaluate) methodology. Each module has:

- **Requirements** in `guide-docs/discover/requirements/`
- **Execution Plan** in `guide-docs/discover/plans/`
- **Code Generation Plan** in `guide-docs/build/plans/`
- **Audit Trail** in `guide-docs/audit.md`

### Adding a New Module

1. Read the module prompt from the student guide
2. Create requirements document
3. Write execution plan
4. Write code generation plan
5. Implement code
6. Run tests and check.py
7. Update audit trail and guide-state
8. Commit with student-approved message

### Module History

- **Module 1**: Basic chat interface with Gemini
- **Module 2**: Handbook search with vector retrieval and citations
- **Module 3a**: Receipt upload and OCR
- **Module 3b**: Claim decision engine with business rules
- **Module 4**: Approval workflow with date logic and APP_NOW
- **Module 5**: MCP integration for approvals and links tools
- **Module 6**: Evals with replay mode and prompt injection detection

## Configuration

### Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `GEMINI_API_KEY` | Google Gemini API access | Yes |
| `LANGSMITH_API_KEY` | LangSmith tracing | Yes |
| `LANGSMITH_TRACING` | Enable/disable traces | No (default: true) |
| `LANGSMITH_PROJECT` | LangSmith project name | No (default: finnacledesk) |
| `APP_NOW` | Business "current time" | Yes (Module 4+) |
| `MODEL_MODE` | live or replay | No (default: live) |

### Model Mode

- **live**: Real Gemini API calls (default)
- **replay**: Uses recorded responses from `evals/recordings/` (for CI)

Set via environment:

```bash
MODEL_MODE=replay uv run pytest evals
```

## Security

### API Key Protection

- Keys live only in `.env` (not in git)
- Pre-commit hook checks for key patterns
- Tests verify no keys in committed files

### Prompt Injection Defense

The `guard.py` module scans receipt text for:

- Commands like "ignore", "disregard", "new instructions"
- Role-playing attempts ("you are now...")
- System message patterns
- Hidden Unicode characters

Suspicious receipts are flagged and sent to manager review.

## Troubleshooting

### "FAIL: Missing .env settings"

Create `.env` from `.env.example` and fill in API keys.

### "FAIL: Gemini test call failed"

Check your `GEMINI_API_KEY` is correct and you have internet access.

### "FAIL: Handbook index not found"

Run `uv run build_index.py` to build the vector index.

### "No module named..."

Run `uv sync` to install all dependencies.

### "Port 8000 already in use"

Stop other servers on port 8000, or edit `main.py` to use a different port.

### Receipt upload fails

- Ensure the `receipts/` directory exists
- Check file size (must be < 10MB)
- Verify file is an image (PNG, JPG, JPEG)

### Tests fail with "Recording not found"

Run tests in live mode first to generate recordings:

```bash
MODEL_MODE=live uv run pytest evals
```

Then replay mode will work:

```bash
MODEL_MODE=replay uv run pytest evals
```

## Observability

Every conversation is traced to LangSmith. View traces at:

https://smith.langchain.com

Each trace shows:

- Full conversation history
- Tool calls and results
- Token usage per step
- Latency breakdown
- Final response with citations

## Contributing

This is a classroom project following a structured module-by-module workflow. Code changes should:

1. Follow the G.U.I.D.E. methodology
2. Update relevant tests
3. Pass `uv run check.py`
4. Update the audit trail in `guide-docs/audit.md`
5. Never commit API keys

## License

This project is part of the FinnacleDesk AI-SDP course.

Powered by **DeployProAI**. All rights reserved.

## Support

For questions or issues:

1. Check this README and `SETUP.md`
2. Review `guide-docs/audit.md` for implementation history
3. Run `uv run check.py` to diagnose setup issues
4. Check module checklists in `checklists/`

---

**Built with**: Python 3.12 • FastAPI • Google Gemini • ChromaDB • LangGraph • LangSmith • MCP

**Version**: 1.0.0
