# FinnacleDesk Architecture

This document provides a comprehensive architectural overview of the FinnacleDesk system, including component diagrams, data flow, and integration patterns.

---

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Browser[Web Browser]
        CLI[Command Line - ask.py]
    end

    subgraph "API Layer"
        FastAPI[FastAPI Server<br/>main.py<br/>Port 8000]
        ChatRoute["/api/chat<br/>POST"]
        ApprovalRoute["/approvals<br/>GET/POST"]
        StaticFiles["/ui/*<br/>Static Files"]
    end

    subgraph "Business Logic Layer"
        Handler[Message Handler<br/>handler.py]
        Agent[LangGraph Agent<br/>agent.py]
        Guard[Prompt Injection Guard<br/>guard.py]
        ReceiptFlow[Receipt State Machine<br/>receipt_flow.py]
    end

    subgraph "AI & Tools Layer"
        Gemini[Google Gemini 2.0<br/>gemini_client.py]
        ModelTools[Tool Definitions<br/>model_tools.py]
        
        subgraph "Tools"
            HandbookSearch[Handbook Search<br/>handbook_search.py]
            ReceiptReader[Receipt OCR<br/>receipt_reader.py]
            ClaimDecision[Claim Decision<br/>claim_decision.py]
            MCPTools[MCP Tools]
        end
    end

    subgraph "MCP Layer"
        MCPRuntime[MCP Runtime<br/>mcp_runtime.py]
        ApprovalsServer[Approvals Server<br/>approvals.py]
        LinksServer[Links Server<br/>links.py]
    end

    subgraph "Data Layer"
        ChromaDB[(ChromaDB<br/>Vector Index<br/>chroma_data/)]
        ClaimsStore[(In-Memory<br/>Claims Store<br/>claims_store.py)]
        CSVData[(CSV Files<br/>data/)]
        Receipts[(Receipt Files<br/>receipts/)]
        Handbook[(Handbook MD<br/>handbook/)]
    end

    subgraph "External Services"
        GeminiAPI[Google Gemini API]
        LangSmith[LangSmith Tracing]
    end

    Browser --> FastAPI
    CLI --> FastAPI
    FastAPI --> ChatRoute
    FastAPI --> ApprovalRoute
    FastAPI --> StaticFiles

    ChatRoute --> Handler
    ApprovalRoute --> ApprovalRoute
    
    Handler --> Guard
    Handler --> ReceiptFlow
    Handler --> MCPRuntime
    
    MCPRuntime --> Agent
    Agent --> Gemini
    Agent --> ModelTools
    
    ModelTools --> HandbookSearch
    ModelTools --> ReceiptReader
    ModelTools --> ClaimDecision
    ModelTools --> MCPTools
    
    MCPTools --> ApprovalsServer
    MCPTools --> LinksServer
    
    HandbookSearch --> ChromaDB
    ReceiptReader --> Receipts
    ReceiptReader --> GeminiAPI
    ClaimDecision --> ClaimsStore
    ClaimDecision --> CSVData
    
    ApprovalsServer --> ClaimsStore
    LinksServer --> CSVData
    
    Gemini --> GeminiAPI
    Handler --> LangSmith
    Agent --> LangSmith

    style FastAPI fill:#2563eb,color:#fff
    style Agent fill:#059669,color:#fff
    style Gemini fill:#dc2626,color:#fff
    style ChromaDB fill:#7c3aed,color:#fff
    style GeminiAPI fill:#ea580c,color:#fff
    style LangSmith fill:#0891b2,color:#fff
```

---

## Conversation Flow Architecture

```mermaid
sequenceDiagram
    participant User as Employee/Browser
    participant API as FastAPI /api/chat
    participant Handler as handler.py
    participant Guard as guard.py
    participant MCP as mcp_runtime.py
    participant Agent as agent.py (LangGraph)
    participant Gemini as Gemini Client
    participant Tools as Tools Layer
    participant Store as Data Stores
    participant LS as LangSmith

    User->>API: POST /api/chat<br/>{message, employee_id}
    API->>Handler: handle(message, employee_id)
    
    Handler->>LS: Start trace
    Handler->>Store: Load employee from CSV
    
    alt Employee not found
        Handler-->>API: Error: Unknown employee
        API-->>User: 403 Forbidden
    end
    
    Handler->>Guard: Check for refusal reasons
    
    alt Should refuse
        Guard-->>Handler: Refusal message
        Handler-->>API: Refusal response
        API-->>User: Display refusal
    end
    
    Handler->>MCP: run_with_mcp(agent.answer)
    
    MCP->>MCP: Start new event loop<br/>in worker thread
    MCP->>MCP: Connect to MCP servers<br/>(approvals, links)
    
    MCP->>Agent: answer(session, text, employee_id)
    
    Agent->>Agent: Initialize LangGraph StateGraph
    
    loop Until answer complete (max 4 AI calls)
        Agent->>Gemini: call_model(messages, tools)
        Gemini-->>Agent: Response + tool calls
        Agent->>LS: Log AI step
        
        alt Model requested tools
            loop For each tool call
                Agent->>Tools: call_tool(tool_name, args)
                
                alt Handbook search
                    Tools->>Store: Query ChromaDB
                    Store-->>Tools: Matching passages
                end
                
                alt Receipt OCR
                    Tools->>Gemini: Extract text from image
                    Gemini-->>Tools: Extracted text
                end
                
                alt Claim decision
                    Tools->>Store: Check rules + employee data
                    Store-->>Tools: Decision result
                end
                
                alt MCP tool
                    Tools->>MCP: Call MCP server tool
                    MCP-->>Tools: Tool result
                end
                
                Tools-->>Agent: Tool result
            end
            Agent->>LS: Log tool step
        else Model provided final answer
            Agent->>Agent: Extract reply text
        end
    end
    
    Agent-->>MCP: Response dict
    MCP->>MCP: Close MCP session
    MCP-->>Handler: Response dict
    
    Handler->>Handler: Add citations from tool results
    Handler->>LS: Complete trace
    Handler-->>API: Final response
    API-->>User: Display answer + steps
```

---

## Receipt Submission Flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> AwaitingUpload: User says "submit receipt"
    
    AwaitingUpload --> Extracting: User uploads image
    
    Extracting --> Scanning: receipt_reader.py<br/>extracts text
    
    Scanning --> AwaitingConfirm: guard.py finds no<br/>prompt injection
    Scanning --> ManagerReview: guard.py detects<br/>hidden instructions
    
    AwaitingConfirm --> Processing: User confirms<br/>"yes"
    AwaitingConfirm --> Idle: User cancels
    AwaitingConfirm --> AwaitingUpload: User uploads<br/>corrected image
    
    Processing --> Deciding: claim_decision.py<br/>applies rules
    
    Deciding --> AutoApproved: Rule AUTO-001/002/003<br/>matches
    Deciding --> ManagerReview: No auto-approval<br/>rule matches
    
    AutoApproved --> [*]: Claim stored with<br/>status "approved"
    ManagerReview --> [*]: Claim stored with<br/>status "pending"
    
    note right of Scanning
        Checks for:
        - ignore/disregard
        - role-playing
        - system commands
        - Unicode tricks
    end note
    
    note right of Deciding
        Rules check:
        - Amount limits
        - Date freshness
        - Employee role
    end note
```

---

## LangGraph Agent Architecture

```mermaid
graph TB
    Start([Start: User Message])
    
    Start --> ModelNode[Model Step<br/>Call Gemini with tools]
    
    ModelNode --> Decision{Response Type?}
    
    Decision -->|Tool Calls| ToolNode[Tool Step<br/>Execute requested tools]
    Decision -->|Final Answer| Extract[Extract Reply Text]
    
    ToolNode --> LoopCheck{AI Calls < 4?}
    
    LoopCheck -->|Yes| ModelNode
    LoopCheck -->|No| ForceEnd[Force End<br/>Return partial state]
    
    Extract --> End([End: Return Response])
    ForceEnd --> End
    
    subgraph "State Management"
        State[State:<br/>- messages<br/>- steps<br/>- tool_results<br/>- tool_calls<br/>- ai_calls<br/>- tokens<br/>- reply]
    end
    
    ModelNode -.Update.-> State
    ToolNode -.Update.-> State
    
    style ModelNode fill:#3b82f6,color:#fff
    style ToolNode fill:#10b981,color:#fff
    style Decision fill:#f59e0b,color:#fff
    style State fill:#8b5cf6,color:#fff
```

---

## Tool Execution Architecture

```mermaid
graph TB
    subgraph "Agent Requests Tool"
        Agent[Agent receives<br/>tool call from Gemini]
    end
    
    Agent --> Router{Tool Type?}
    
    Router -->|handbook_search| HSFlow[Handbook Search Flow]
    Router -->|receipt_reader| RRFlow[Receipt Reader Flow]
    Router -->|claim_decision| CDFlow[Claim Decision Flow]
    Router -->|MCP tool| MCPFlow[MCP Tool Flow]
    
    subgraph "Handbook Search"
        HSFlow --> HS1[Parse query]
        HS1 --> HS2[Generate embedding<br/>via Gemini]
        HS2 --> HS3[Query ChromaDB<br/>with similarity search]
        HS3 --> HS4[Return top 3 passages<br/>with rule IDs + scores]
    end
    
    subgraph "Receipt Reader"
        RRFlow --> RR1[Load image from<br/>receipts/ folder]
        RR1 --> RR2[Send to Gemini Vision<br/>with OCR prompt]
        RR2 --> RR3[Parse JSON response<br/>extract fields]
        RR3 --> RR4[Return structured data:<br/>amount, date, merchant, description]
    end
    
    subgraph "Claim Decision"
        CDFlow --> CD1[Load employee data<br/>from CSV]
        CD1 --> CD2[Check APP_NOW<br/>for date freshness]
        CD2 --> CD3[Evaluate rules<br/>in priority order]
        CD3 --> CD4[Generate claim ID<br/>CLM-YYYYMMDD-NN]
        CD4 --> CD5[Store in claims_store]
        CD5 --> CD6[Return decision:<br/>approved/pending + rule]
    end
    
    subgraph "MCP Tools"
        MCPFlow --> MCP1{Which Server?}
        MCP1 -->|approvals| AS[Approvals Server]
        MCP1 -->|links| LS[Links Server]
        
        AS --> AS1[get_pending_approvals<br/>or decide_approval]
        LS --> LS1[get_employee_data<br/>or get_manager_of]
        
        AS1 --> AS2[Query claims_store<br/>or update claim]
        LS1 --> LS2[Query CSV files]
        
        AS2 --> MCPResult[Return tool result]
        LS2 --> MCPResult
    end
    
    HS4 --> Return[Return to Agent]
    RR4 --> Return
    CD6 --> Return
    MCPResult --> Return
    
    Return --> Agent
    
    style HSFlow fill:#8b5cf6,color:#fff
    style RRFlow fill:#ec4899,color:#fff
    style CDFlow fill:#14b8a6,color:#fff
    style MCPFlow fill:#f97316,color:#fff
```

---

## Data Model Architecture

```mermaid
erDiagram
    EMPLOYEE {
        string employee_id PK
        string name
        string email
        string role
        string department
    }
    
    MANAGER {
        string employee_id FK
        string manager_id FK
    }
    
    CLAIM {
        string claim_id PK
        string employee_id FK
        string status
        string rule_applied
        float amount
        datetime receipt_date
        datetime submitted_at
        string decision
        string decided_by
        datetime decided_at
        string receipt_path
        json receipt_data
    }
    
    HANDBOOK_PASSAGE {
        string rule_id PK
        string title
        string full_text
        vector embedding
        float[] vector_data
    }
    
    RECEIPT_FILE {
        string filename PK
        string claim_id FK
        binary image_data
        string content_type
    }
    
    CONVERSATION {
        string conversation_id PK
        string employee_id FK
        json messages
        json state
        datetime created_at
        datetime updated_at
    }
    
    EMPLOYEE ||--o{ CLAIM : "submits"
    EMPLOYEE ||--o| MANAGER : "reports to"
    EMPLOYEE ||--o{ CONVERSATION : "has"
    CLAIM ||--|| RECEIPT_FILE : "references"
    HANDBOOK_PASSAGE ||--o{ CLAIM : "cited in decision"
    MANAGER ||--o{ CLAIM : "approves/denies"
```

---

## MCP Integration Architecture

```mermaid
graph TB
    subgraph "Main Process"
        FastAPI[FastAPI Main Process]
        Handler[handler.py]
        MCPRuntime[mcp_runtime.py]
    end
    
    subgraph "Worker Thread with New Event Loop"
        WorkerLoop[asyncio Event Loop]
        MCPSession[MCP ClientSession]
        Agent[agent.py]
    end
    
    subgraph "MCP Server Process (stdio)"
        MCPMain[finnacle_mcp_server/__main__.py]
        ApprovalsServer[approvals.py<br/>ApprovalsServer]
        LinksServer[links.py<br/>LinksServer]
        
        ApprovalsServer --> AppTools[Tools:<br/>get_pending_approvals<br/>decide_approval]
        LinksServer --> LinkTools[Tools:<br/>get_employee_data<br/>get_manager_of]
    end
    
    subgraph "Shared Data"
        ClaimsStore[(claims_store.py<br/>In-Memory Dict)]
        CSVFiles[(data/<br/>employees.csv<br/>managers.csv)]
    end
    
    FastAPI --> Handler
    Handler --> MCPRuntime
    
    MCPRuntime -->|1. Create thread| WorkerLoop
    MCPRuntime -->|2. Copy tracing context| WorkerLoop
    
    WorkerLoop -->|3. Connect via stdio| MCPMain
    
    MCPMain --> ApprovalsServer
    MCPMain --> LinksServer
    
    WorkerLoop --> MCPSession
    MCPSession -->|4. List tools| MCPMain
    
    MCPSession --> Agent
    
    Agent -->|5. Call tool| MCPSession
    MCPSession -->|6. JSON-RPC call| MCPMain
    
    MCPMain -->|7. Route to server| ApprovalsServer
    MCPMain -->|7. Route to server| LinksServer
    
    AppTools -->|8. Access data| ClaimsStore
    LinkTools -->|8. Access data| CSVFiles
    
    AppTools -->|9. Return result| MCPMain
    LinkTools -->|9. Return result| MCPMain
    
    MCPMain -->|10. JSON-RPC response| MCPSession
    MCPSession -->|11. Tool result| Agent
    
    Agent -->|12. Complete| WorkerLoop
    WorkerLoop -->|13. Close session| MCPMain
    WorkerLoop -->|14. Return result| MCPRuntime
    MCPRuntime -->|15. Response| Handler
    
    style FastAPI fill:#2563eb,color:#fff
    style WorkerLoop fill:#059669,color:#fff
    style MCPMain fill:#dc2626,color:#fff
    style ClaimsStore fill:#7c3aed,color:#fff
    style CSVFiles fill:#f59e0b,color:#fff
```

---

## Approval Workflow Architecture

```mermaid
sequenceDiagram
    participant E as Employee
    participant Desk as FinnacleDesk
    participant Store as Claims Store
    participant M as Manager
    participant UI as Approval UI
    
    E->>Desk: Submit receipt
    Desk->>Desk: Extract & validate
    Desk->>Desk: Apply business rules
    
    alt Auto-approval matches
        Desk->>Store: Store claim<br/>status=approved<br/>rule=AUTO-001/002/003
        Desk->>E: ✅ Approved!<br/>Claim ID: CLM-xxx
    else No auto-approval
        Desk->>Store: Store claim<br/>status=pending<br/>decision=manager_review
        Desk->>E: Sent to manager
    end
    
    M->>UI: Visit /approvals
    UI->>Store: get_pending_approvals()
    Store-->>UI: List of pending claims
    UI->>M: Show approval dashboard
    
    M->>UI: Click "Review" on claim
    UI->>M: Show receipt image +<br/>extracted details +<br/>rule reason
    
    M->>UI: Click "Approve" or "Deny"
    UI->>Store: decide_approval(claim_id, decision)
    Store->>Store: Update claim:<br/>status=approved/denied<br/>decided_by=manager_id<br/>decided_at=timestamp
    Store-->>UI: Success
    UI->>M: Show updated list
    
    Note over E,UI: Future: notify employee<br/>of manager decision
```

---

## Security Architecture

```mermaid
graph TB
    subgraph "Attack Surface"
        UserInput[User Message]
        ReceiptImage[Receipt Upload]
        APIKeys[API Keys]
    end
    
    subgraph "Defense Layer 1: Input Validation"
        EmployeeCheck[Employee ID Validation<br/>handler.py]
        FileCheck[File Type & Size Check<br/>main.py]
        EnvCheck[Environment Variable Check<br/>check.py]
    end
    
    subgraph "Defense Layer 2: Prompt Injection Guard"
        Guard[guard.py]
        
        Guard --> P1[Pattern Detection:<br/>ignore, disregard,<br/>new instructions]
        Guard --> P2[Role-Play Detection:<br/>you are now...,<br/>act as...]
        Guard --> P3[System Message Detection:<br/>system:, [SYSTEM]]
        Guard --> P4[Unicode Trick Detection:<br/>zero-width chars,<br/>hidden formatting]
    end
    
    subgraph "Defense Layer 3: Business Rules"
        Rules[claim_decision.py]
        
        Rules --> R1[Amount Limits:<br/>No auto-approval > ₹2000]
        Rules --> R2[Date Validation:<br/>Fresh receipts only<br/>for auto-approval]
        Rules --> R3[Role Validation:<br/>Manager privilege checks]
    end
    
    subgraph "Defense Layer 4: Data Protection"
        KeyProtect[API Key Protection]
        
        KeyProtect --> K1[.env not in git<br/>.gitignore]
        KeyProtect --> K2[Pre-commit hook:<br/>grep for key patterns]
        KeyProtect --> K3[No keys in recordings<br/>or test files]
    end
    
    subgraph "Response Actions"
        Block[Block Request]
        Route[Route to Manager]
        Allow[Allow with Logging]
    end
    
    UserInput --> EmployeeCheck
    ReceiptImage --> FileCheck
    ReceiptImage --> Guard
    
    EmployeeCheck -->|Invalid| Block
    FileCheck -->|Invalid| Block
    Guard -->|Suspicious| Route
    
    Guard -->|Clean| Rules
    Rules -->|Pass| Allow
    Rules -->|Risky| Route
    
    APIKeys --> EnvCheck
    EnvCheck --> KeyProtect
    KeyProtect --> Allow
    
    style Guard fill:#dc2626,color:#fff
    style Rules fill:#f59e0b,color:#fff
    style KeyProtect fill:#10b981,color:#fff
    style Block fill:#ef4444,color:#fff
    style Route fill:#f97316,color:#fff
    style Allow fill:#22c55e,color:#fff
```

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        Dev[Developer Machine]
        DevEnv[.env with API keys]
        DevDB[Local ChromaDB]
    end
    
    subgraph "CI/CD Pipeline - GitHub Actions"
        GHA[GitHub Actions]
        
        GHA --> Build[Build Step:<br/>uv sync]
        GHA --> Test[Test Step:<br/>pytest unit tests]
        GHA --> Evals[Eval Step:<br/>MODEL_MODE=replay<br/>pytest evals]
        GHA --> Coverage[Coverage Report]
        
        Test --> Pass{All Pass?}
        Evals --> Pass
        
        Pass -->|Yes| Success[✅ Build Success]
        Pass -->|No| Fail[❌ Build Failure]
    end
    
    subgraph "Replay Mode (CI)"
        Recordings[evals/recordings/<br/>Recorded Gemini responses]
        ModelMode[MODEL_MODE=replay]
        
        ModelMode --> NoAPI[No Gemini API calls]
        Recordings --> NoAPI
    end
    
    subgraph "Production-Ready Artifacts"
        Success --> Docker[Docker Image<br/>Optional]
        Success --> Package[Python Package<br/>via uv]
    end
    
    subgraph "Observability"
        LS[LangSmith]
        Traces[Conversation Traces]
        Metrics[Token Usage, Latency]
        
        Dev --> LS
        LS --> Traces
        LS --> Metrics
    end
    
    Dev --> DevEnv
    Dev --> DevDB
    Dev --> GHA
    
    Evals --> Recordings
    
    style GHA fill:#2563eb,color:#fff
    style Success fill:#22c55e,color:#fff
    style Fail fill:#ef4444,color:#fff
    style NoAPI fill:#10b981,color:#fff
    style LS fill:#0891b2,color:#fff
```

---

## Technology Stack Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        HTML[HTML/CSS/JavaScript]
        Chat[Chat Interface<br/>ui/index.html]
        Approval[Approval Dashboard<br/>ui/approvals.html]
    end
    
    subgraph "API Layer"
        FastAPI[FastAPI Framework]
        Uvicorn[Uvicorn ASGI Server]
        Pydantic[Pydantic Models]
    end
    
    subgraph "Application Layer"
        Handler[Message Handler]
        Agent[LangGraph Agent]
        Tools[Tool Implementations]
        Guard[Security Guard]
    end
    
    subgraph "AI/ML Layer"
        Gemini[Google Gemini SDK<br/>google-genai]
        Embeddings[Text Embeddings]
        Vision[Vision API]
    end
    
    subgraph "Integration Layer"
        MCP[Model Context Protocol<br/>mcp 1.30.0]
        LangSmith[LangSmith SDK<br/>Tracing]
        LangGraph[LangGraph 1.2.16<br/>Orchestration]
    end
    
    subgraph "Data Layer"
        ChromaDB[ChromaDB 1.5.9<br/>Vector Database]
        CSV[CSV Files]
        FileSystem[Local File System]
        Memory[In-Memory Store]
    end
    
    subgraph "Infrastructure"
        Python[Python 3.12+]
        UV[uv Package Manager]
        Pytest[Pytest Testing]
        DotEnv[python-dotenv]
    end
    
    HTML --> FastAPI
    Chat --> FastAPI
    Approval --> FastAPI
    
    FastAPI --> Uvicorn
    FastAPI --> Pydantic
    FastAPI --> Handler
    
    Handler --> Agent
    Handler --> Guard
    Handler --> Tools
    
    Agent --> LangGraph
    Agent --> Gemini
    Tools --> Gemini
    
    Gemini --> Embeddings
    Gemini --> Vision
    
    Agent --> MCP
    Handler --> LangSmith
    
    Tools --> ChromaDB
    Tools --> CSV
    Tools --> FileSystem
    Tools --> Memory
    
    FastAPI --> Python
    Gemini --> Python
    ChromaDB --> Python
    
    Python --> UV
    Python --> Pytest
    Python --> DotEnv
    
    style FastAPI fill:#2563eb,color:#fff
    style Gemini fill:#dc2626,color:#fff
    style LangGraph fill:#059669,color:#fff
    style ChromaDB fill:#7c3aed,color:#fff
    style MCP fill:#f97316,color:#fff
```

---

## Key Architecture Principles

### 1. **Separation of Concerns**
- **API Layer** handles HTTP/routing (main.py)
- **Business Logic** handles conversation flow (handler.py)
- **AI Layer** handles model interactions (agent.py, gemini_client.py)
- **Data Layer** handles storage (claims_store.py, ChromaDB, CSV)

### 2. **Async-First Design**
- FastAPI with async routes
- MCP runs in worker threads with dedicated event loops
- Gemini client uses async/await throughout
- Prevents blocking on I/O operations

### 3. **Tool-Based Architecture**
- Gemini model decides which tools to call
- Tools are registered via MCP and local definitions
- Agent orchestrates tool execution via LangGraph
- Clear separation between tool definition and execution

### 4. **State Machine for Complex Flows**
- Receipt submission uses explicit state transitions
- States: idle → awaiting_upload → extracting → awaiting_confirm → processing
- State persisted in conversation context
- Clear error handling at each state

### 5. **Defense in Depth Security**
- Multiple layers: input validation, guard checks, business rules
- Prompt injection detection before AI processing
- API key protection with pre-commit hooks
- Manager review as fallback for risky claims

### 6. **Testability**
- Replay mode for deterministic CI testing
- Recorded Gemini responses eliminate API costs in CI
- Comprehensive test suite: unit, integration, evals
- 100% code coverage target

### 7. **Observability**
- LangSmith tracing for every conversation
- Step-by-step logging of tool calls
- Token usage tracking
- Latency measurements

### 8. **Modular Design**
- Each module is self-contained
- Clear interfaces between components
- Easy to test components in isolation
- Simple to extend with new tools

---

## Component Responsibilities

| Component | Responsibility | Input | Output |
|-----------|---------------|-------|--------|
| `main.py` | HTTP server, routing, static files | HTTP requests | HTTP responses, HTML pages |
| `handler.py` | Orchestrate conversation flow | Message + employee ID | Response dict with reply, steps, citations |
| `agent.py` | LangGraph agent, tool routing | User message, MCP session | Response with AI answer and tool results |
| `gemini_client.py` | Gemini API wrapper | Prompt, tools, images | Model response with text/tool calls |
| `guard.py` | Prompt injection detection | Text to scan | Refusal reason or None |
| `handbook_search.py` | Vector search in handbook | Query text | Top 3 passages with rule IDs, scores |
| `receipt_reader.py` | OCR extraction from receipts | Image file path | Structured receipt data (amount, date, merchant) |
| `receipt_flow.py` | Receipt submission state machine | Message, state, attachments | Updated state, next prompt |
| `claim_decision.py` | Apply business rules | Receipt data, employee ID | Decision (approved/pending), rule ID |
| `claim_rules.py` | Rule definitions | Receipt + employee context | Rule match result |
| `claims_store.py` | In-memory claim storage | Claim data | Stored claim with ID |
| `approvals.py` | MCP approvals server | MCP tool calls | Pending claims list, decision updates |
| `links.py` | MCP links server | MCP tool calls | Employee data, manager relationships |
| `mcp_runtime.py` | MCP lifecycle management | Async work function | Work result with MCP session |
| `app_now.py` | Business "current time" | None | Parsed APP_NOW datetime |
| `model_tools.py` | Tool registration, execution | Tool name, args | Tool result |
| `model_mode.py` | Switch live/replay mode | MODE env var | Gemini response (live or recorded) |

---

## Data Flow Patterns

### Pattern 1: Simple Handbook Question
```
User → FastAPI → handler → MCP runtime → agent → handbook_search → ChromaDB
                                                       ↓
ChromaDB → passages → agent → Gemini (with context) → answer → handler → response
```

### Pattern 2: Receipt Submission
```
User uploads image → FastAPI → handler → receipt_flow (awaiting_upload)
                                             ↓
receipt_reader → Gemini Vision → extract text → guard → check
                                                          ↓
If clean: receipt_flow (awaiting_confirm) → show extracted data → user confirms
                                                                        ↓
claim_decision → apply rules → claims_store → save claim → response
```

### Pattern 3: MCP Tool Call
```
User asks "what approvals are pending?" → handler → agent → Gemini (with tools)
                                                              ↓
Gemini returns tool_call: get_pending_approvals → agent → MCP session
                                                              ↓
MCP → approvals server → claims_store → query → results → MCP → agent
                                                                    ↓
agent → Gemini (with tool results) → format answer → response
```

---

## Scaling Considerations

### Current Architecture (Single Instance)
- **Strengths**: Simple, easy to develop and debug
- **Limitations**: Single-process, in-memory claims store, local file storage
- **Suitable for**: Development, classroom, small teams

### Future Scaling Options

1. **Horizontal Scaling**
   - Replace in-memory claims_store with Redis or PostgreSQL
   - Use S3/cloud storage for receipts instead of local disk
   - Load balance across multiple FastAPI instances
   - Session affinity not required (stateless API)

2. **Database Migration**
   - PostgreSQL for claims, employees, managers
   - Keep ChromaDB for vector search (or migrate to Pinecone/Weaviate)
   - Add database migrations with Alembic

3. **Async Optimization**
   - Current MCP runs in worker thread; consider full async
   - Connection pooling for database
   - Caching layer (Redis) for frequently-accessed data

4. **Observability Enhancement**
   - Prometheus metrics for API latency, token usage
   - Grafana dashboards
   - Error tracking with Sentry
   - Log aggregation with ELK stack

---

## Conclusion

FinnacleDesk is architected as a modular, tool-based AI system with clear separation of concerns. The architecture supports:

- **Maintainability**: Each component has a single responsibility
- **Testability**: Replay mode and comprehensive test coverage
- **Security**: Multi-layer defense against attacks
- **Observability**: Full tracing and logging
- **Extensibility**: Easy to add new tools and capabilities

The use of modern patterns (async/await, MCP, LangGraph, vector search) makes it a production-ready foundation for AI-powered service desk applications.
