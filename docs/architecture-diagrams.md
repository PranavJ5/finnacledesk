# FinnacleDesk Architecture Diagrams

This file contains all architecture diagrams in Mermaid format. You can:
- View them in GitHub (automatic rendering)
- Use Mermaid Live Editor: https://mermaid.live
- Render with any Mermaid-compatible tool
- Include in documentation sites

---

## 1. System Overview Diagram

```mermaid
graph LR
    User[👤 Employee] -->|HTTP| Web[🌐 Web UI]
    User -->|CLI| Ask[💻 ask.py]
    
    Web --> API[⚡ FastAPI Server]
    Ask --> API
    
    API --> Handler[🎯 Handler]
    Handler --> Agent[🤖 LangGraph Agent]
    
    Agent --> Gemini[🔮 Google Gemini]
    Agent --> Tools[🛠️ Tools]
    
    Tools --> Search[📚 Handbook Search]
    Tools --> OCR[📄 Receipt OCR]
    Tools --> Rules[⚖️ Business Rules]
    Tools --> MCP[🔌 MCP Tools]
    
    Search --> Vector[(🗄️ ChromaDB)]
    Rules --> Store[(💾 Claims Store)]
    MCP --> Data[(📊 CSV Data)]
    
    Gemini -.->|API| Cloud[☁️ Google Cloud]
    Handler -.->|Traces| LS[📊 LangSmith]
    
    style API fill:#2563eb,color:#fff
    style Agent fill:#059669,color:#fff
    style Gemini fill:#dc2626,color:#fff
    style Vector fill:#7c3aed,color:#fff
```

---

## 2. Component Architecture (Detailed)

```mermaid
graph TB
    subgraph "🎨 Frontend"
        UI1[index.html<br/>Chat Interface]
        UI2[approvals.html<br/>Manager Dashboard]
    end
    
    subgraph "🌐 API Server"
        Main[main.py<br/>FastAPI App]
        ChatAPI[POST /api/chat]
        ApprovalAPI[GET/POST /approvals/*]
        Static[Static File Server]
    end
    
    subgraph "🧠 Business Logic"
        Handler[handler.py<br/>Message Router]
        Guard[guard.py<br/>Security Scanner]
        RecFlow[receipt_flow.py<br/>State Machine]
    end
    
    subgraph "🤖 AI Engine"
        Agent[agent.py<br/>LangGraph Orchestrator]
        GeminiClient[gemini_client.py<br/>API Wrapper]
        ModelTools[model_tools.py<br/>Tool Registry]
    end
    
    subgraph "🛠️ Tools"
        T1[handbook_search.py]
        T2[receipt_reader.py]
        T3[claim_decision.py]
        T4[claim_rules.py]
    end
    
    subgraph "🔌 MCP Layer"
        MCPRun[mcp_runtime.py<br/>Lifecycle Manager]
        MCP1[approvals.py<br/>Approvals Server]
        MCP2[links.py<br/>Links Server]
    end
    
    subgraph "💾 Data"
        DB1[(ChromaDB<br/>Vectors)]
        DB2[(Claims Store<br/>In-Memory)]
        DB3[(CSV Files<br/>Employees/Managers)]
        DB4[(File System<br/>Receipts)]
    end
    
    UI1 --> Main
    UI2 --> Main
    Main --> ChatAPI
    Main --> ApprovalAPI
    Main --> Static
    
    ChatAPI --> Handler
    ApprovalAPI --> DB2
    
    Handler --> Guard
    Handler --> RecFlow
    Handler --> MCPRun
    
    MCPRun --> Agent
    Agent --> GeminiClient
    Agent --> ModelTools
    
    ModelTools --> T1
    ModelTools --> T2
    ModelTools --> T3
    T3 --> T4
    
    ModelTools --> MCP1
    ModelTools --> MCP2
    
    T1 --> DB1
    T2 --> DB4
    T3 --> DB2
    T3 --> DB3
    
    MCP1 --> DB2
    MCP2 --> DB3
    
    GeminiClient -.->|API Calls| Cloud[☁️ Gemini API]
    
    style Main fill:#2563eb,color:#fff
    style Agent fill:#059669,color:#fff
    style GeminiClient fill:#dc2626,color:#fff
    style DB1 fill:#7c3aed,color:#fff
```

---

## 3. Request Flow Sequence

```mermaid
sequenceDiagram
    actor User as 👤 Employee
    participant UI as 🎨 Web UI
    participant API as ⚡ FastAPI
    participant Handler as 🎯 Handler
    participant Agent as 🤖 Agent
    participant Gemini as 🔮 Gemini
    participant Tools as 🛠️ Tools
    participant Data as 💾 Data
    
    User->>UI: Type message
    UI->>API: POST /api/chat
    API->>Handler: handle(msg, emp_id)
    
    Handler->>Data: Validate employee
    Data-->>Handler: ✅ Valid
    
    Handler->>Handler: Check guard
    
    Handler->>Agent: answer(session, text, id)
    
    loop Until answer complete
        Agent->>Gemini: Call with tools
        Gemini-->>Agent: Response + tool calls
        
        alt Tool requested
            Agent->>Tools: Execute tool
            Tools->>Data: Query/Update
            Data-->>Tools: Result
            Tools-->>Agent: Tool result
        else Final answer
            Agent->>Agent: Extract reply
        end
    end
    
    Agent-->>Handler: Response dict
    Handler->>Handler: Add citations
    Handler-->>API: JSON response
    API-->>UI: Display response
    UI-->>User: Show answer + steps
```

---

## 4. Receipt Submission State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: Initial state
    
    Idle --> AwaitingUpload: "submit receipt"
    
    AwaitingUpload --> Extracting: Image uploaded
    
    Extracting --> GuardCheck: OCR complete
    
    GuardCheck --> AwaitingConfirm: ✅ Clean
    GuardCheck --> ManagerReview: ⚠️ Suspicious
    
    AwaitingConfirm --> Processing: "yes" (confirmed)
    AwaitingConfirm --> AwaitingUpload: Upload new image
    AwaitingConfirm --> Idle: "cancel"
    
    Processing --> RuleCheck: Extract data
    
    RuleCheck --> AutoApproved: Rule matches
    RuleCheck --> ManagerReview: No auto-rule
    
    AutoApproved --> [*]: Claim stored
    ManagerReview --> [*]: Pending approval
    
    note right of GuardCheck
        Scans for:
        • Prompt injection
        • Hidden instructions
        • Unicode tricks
    end note
    
    note right of RuleCheck
        Applies rules:
        • AUTO-001: Small amount
        • AUTO-002: Manager small
        • AUTO-003: Manager fresh
    end note
```

---

## 5. LangGraph Agent Flow

```mermaid
flowchart TD
    Start([User Message]) --> Init[Initialize State]
    
    Init --> Model[🤖 Model Step<br/>Call Gemini with tools]
    
    Model --> Check{Has Tool Calls?}
    
    Check -->|Yes| Tool[🛠️ Tool Step<br/>Execute requested tools]
    Check -->|No| Answer[📝 Extract Final Answer]
    
    Tool --> ToolExec[Execute Each Tool:<br/>• handbook_search<br/>• receipt_reader<br/>• claim_decision<br/>• MCP tools]
    
    ToolExec --> ToolResult[Collect Tool Results]
    
    ToolResult --> Count{AI Calls < 4?}
    
    Count -->|Yes| Model
    Count -->|No| Limit[⚠️ Max Iterations<br/>Return Partial]
    
    Answer --> End([Return Response])
    Limit --> End
    
    style Model fill:#3b82f6,color:#fff
    style Tool fill:#10b981,color:#fff
    style Answer fill:#22c55e,color:#fff
    style Limit fill:#f59e0b,color:#000
```

---

## 6. Tool Execution Routing

```mermaid
graph TD
    Agent[🤖 Agent Receives<br/>Tool Call Request]
    
    Agent --> Router{Tool Type?}
    
    Router -->|handbook_search| HS[📚 Handbook Search]
    Router -->|receipt_reader| RR[📄 Receipt Reader]
    Router -->|claim_decision| CD[⚖️ Claim Decision]
    Router -->|get_pending_approvals| MCP1[🔌 MCP: Approvals]
    Router -->|get_employee_data| MCP2[🔌 MCP: Links]
    
    HS --> HS1[Generate embedding]
    HS1 --> HS2[Query ChromaDB]
    HS2 --> HS3[Return passages]
    
    RR --> RR1[Load receipt image]
    RR1 --> RR2[Gemini Vision OCR]
    RR2 --> RR3[Parse JSON]
    
    CD --> CD1[Load employee data]
    CD1 --> CD2[Check date rules]
    CD2 --> CD3[Apply business rules]
    CD3 --> CD4[Store claim]
    
    MCP1 --> MCP1A[Query claims_store]
    MCP2 --> MCP2A[Query CSV files]
    
    HS3 --> Result[📊 Return to Agent]
    RR3 --> Result
    CD4 --> Result
    MCP1A --> Result
    MCP2A --> Result
    
    style HS fill:#8b5cf6,color:#fff
    style RR fill:#ec4899,color:#fff
    style CD fill:#14b8a6,color:#fff
    style MCP1 fill:#f97316,color:#fff
    style MCP2 fill:#f97316,color:#fff
```

---

## 7. MCP Architecture

```mermaid
graph TB
    subgraph "Main Process"
        FastAPI[⚡ FastAPI Server]
        Handler[🎯 handler.py]
        MCPRuntime[🔌 mcp_runtime.py]
    end
    
    subgraph "Worker Thread"
        EventLoop[⚙️ asyncio<br/>Event Loop]
        Session[🔗 MCP<br/>ClientSession]
        Agent[🤖 agent.py]
    end
    
    subgraph "MCP Server Process (stdio)"
        Server[🖥️ MCP Server<br/>__main__.py]
        
        Server --> AS[📋 Approvals<br/>Server]
        Server --> LS[🔗 Links<br/>Server]
        
        AS --> AST[get_pending_approvals<br/>decide_approval]
        LS --> LST[get_employee_data<br/>get_manager_of]
    end
    
    subgraph "Data"
        Claims[(💾 Claims Store)]
        CSV[(📊 CSV Files)]
    end
    
    FastAPI --> Handler
    Handler -->|1. Create| MCPRuntime
    MCPRuntime -->|2. Spawn| EventLoop
    EventLoop -->|3. Connect stdio| Server
    EventLoop --> Session
    Session -->|4. List tools| Server
    Session --> Agent
    Agent -->|5. Call tool| Session
    Session -->|6. JSON-RPC| Server
    Server -->|7. Route| AS
    Server -->|7. Route| LS
    AS --> Claims
    LS --> CSV
    AS -->|8. Result| Server
    LS -->|8. Result| Server
    Server -->|9. Response| Session
    Session -->|10. Result| Agent
    Agent -->|11. Done| EventLoop
    EventLoop -->|12. Close| Server
    EventLoop -->|13. Return| MCPRuntime
    
    style FastAPI fill:#2563eb,color:#fff
    style EventLoop fill:#059669,color:#fff
    style Server fill:#dc2626,color:#fff
    style Claims fill:#7c3aed,color:#fff
```

---

## 8. Security Architecture

```mermaid
graph TB
    subgraph "🚪 Entry Points"
        Input1[User Message]
        Input2[Receipt Upload]
        Input3[API Keys]
    end
    
    subgraph "🛡️ Layer 1: Input Validation"
        V1[Employee ID Check]
        V2[File Type/Size Check]
        V3[Environment Check]
    end
    
    subgraph "🔍 Layer 2: Content Scanning"
        Guard[guard.py]
        
        Guard --> G1[Pattern Detection<br/>ignore, disregard]
        Guard --> G2[Role-Play Detection<br/>you are now...]
        Guard --> G3[System Message<br/>Detection]
        Guard --> G4[Unicode Tricks<br/>Detection]
    end
    
    subgraph "⚖️ Layer 3: Business Rules"
        Rules[claim_decision.py]
        
        Rules --> R1[Amount Limits]
        Rules --> R2[Date Validation]
        Rules --> R3[Role Validation]
    end
    
    subgraph "🔐 Layer 4: Key Protection"
        KeyGuard[Key Protection]
        
        KeyGuard --> K1[.env not in git]
        KeyGuard --> K2[Pre-commit hook]
        KeyGuard --> K3[No keys in tests]
    end
    
    subgraph "⚡ Actions"
        A1[❌ Block]
        A2[⚠️ Route to Manager]
        A3[✅ Allow]
    end
    
    Input1 --> V1
    Input2 --> V2
    Input2 --> Guard
    Input3 --> V3
    
    V1 -->|Invalid| A1
    V2 -->|Invalid| A1
    Guard -->|Suspicious| A2
    Guard -->|Clean| Rules
    Rules -->|Pass| A3
    Rules -->|Risky| A2
    V3 --> KeyGuard
    KeyGuard --> A3
    
    style Guard fill:#dc2626,color:#fff
    style Rules fill:#f59e0b,color:#fff
    style KeyGuard fill:#10b981,color:#fff
    style A1 fill:#ef4444,color:#fff
    style A2 fill:#f97316,color:#fff
    style A3 fill:#22c55e,color:#fff
```

---

## 9. Data Model (Entity Relationship)

```mermaid
erDiagram
    EMPLOYEE ||--o{ CLAIM : submits
    EMPLOYEE ||--o| MANAGER : "reports to"
    EMPLOYEE ||--o{ CONVERSATION : has
    MANAGER ||--o{ CLAIM : "approves/denies"
    CLAIM ||--|| RECEIPT : references
    HANDBOOK ||--o{ CLAIM : "cited in"
    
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
    }
    
    RECEIPT {
        string filename PK
        string claim_id FK
        binary image_data
        string extracted_text
    }
    
    HANDBOOK {
        string rule_id PK
        string title
        string full_text
        vector embedding
    }
    
    CONVERSATION {
        string conv_id PK
        string employee_id FK
        json messages
        json state
        datetime updated_at
    }
```

---

## 10. Deployment & CI/CD

```mermaid
graph TB
    subgraph "👨‍💻 Development"
        Dev[Developer]
        Local[Local Environment]
        Env[.env with keys]
        DB[Local ChromaDB]
    end
    
    subgraph "🔄 Version Control"
        Git[Git Repository]
        GH[GitHub]
    end
    
    subgraph "🚀 CI/CD Pipeline"
        GHA[GitHub Actions]
        
        GHA --> Step1[1️⃣ Install<br/>uv sync]
        Step1 --> Step2[2️⃣ Unit Tests<br/>pytest tests/]
        Step2 --> Step3[3️⃣ Evals<br/>MODEL_MODE=replay]
        Step3 --> Step4[4️⃣ Coverage<br/>pytest --cov]
        
        Step4 --> Pass{All Pass?}
        
        Pass -->|✅ Yes| Success[Build Success]
        Pass -->|❌ No| Fail[Build Failed]
    end
    
    subgraph "📊 Replay Mode"
        Replay[MODEL_MODE=replay]
        Recordings[evals/recordings/]
        
        Replay --> NoAPI[No API Calls<br/>$0 cost]
        Recordings --> NoAPI
    end
    
    subgraph "📦 Artifacts"
        Success --> Docker[🐳 Docker Image]
        Success --> Package[📦 Python Package]
    end
    
    subgraph "📈 Observability"
        LS[LangSmith]
        Traces[Conversation Traces]
        Metrics[Token Usage]
    end
    
    Dev --> Local
    Local --> Env
    Local --> DB
    Dev --> Git
    Git --> GH
    GH --> GHA
    
    Step3 --> Replay
    Replay --> Recordings
    
    Local -.->|Tracing| LS
    LS --> Traces
    LS --> Metrics
    
    style GHA fill:#2563eb,color:#fff
    style Success fill:#22c55e,color:#fff
    style Fail fill:#ef4444,color:#fff
    style NoAPI fill:#10b981,color:#fff
    style LS fill:#0891b2,color:#fff
```

---

## 11. Technology Stack (Layered)

```mermaid
graph TB
    subgraph "🎨 Presentation"
        L1[HTML/CSS/JavaScript<br/>Static Files]
    end
    
    subgraph "🌐 API"
        L2[FastAPI + Uvicorn<br/>Pydantic Models]
    end
    
    subgraph "🧠 Application"
        L3[handler.py<br/>agent.py<br/>receipt_flow.py<br/>guard.py]
    end
    
    subgraph "🤖 AI/ML"
        L4[Google Gemini SDK<br/>Text + Vision<br/>Embeddings]
    end
    
    subgraph "🔌 Integration"
        L5[MCP 1.30.0<br/>LangGraph 1.2.16<br/>LangSmith SDK]
    end
    
    subgraph "💾 Data"
        L6[ChromaDB 1.5.9<br/>CSV Files<br/>File System<br/>In-Memory Store]
    end
    
    subgraph "⚙️ Infrastructure"
        L7[Python 3.12+<br/>uv Package Manager<br/>Pytest + Coverage<br/>python-dotenv]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L3 --> L5
    L4 --> L6
    L5 --> L6
    L2 --> L7
    L3 --> L7
    L4 --> L7
    L5 --> L7
    L6 --> L7
    
    style L2 fill:#2563eb,color:#fff
    style L4 fill:#dc2626,color:#fff
    style L5 fill:#059669,color:#fff
    style L6 fill:#7c3aed,color:#fff
```

---

## How to Use These Diagrams

### In GitHub
- These Mermaid diagrams render automatically in GitHub's markdown viewer
- Just view `ARCHITECTURE.md` or this file on GitHub

### In Mermaid Live Editor
1. Go to https://mermaid.live
2. Copy any diagram code block
3. Paste into the editor
4. Download as PNG/SVG

### In Documentation Sites
- Supports: GitBook, Docusaurus, MkDocs (with plugin), Confluence, Notion
- Most markdown-based docs support Mermaid natively

### In VS Code
- Install "Markdown Preview Mermaid Support" extension
- Preview this file with Ctrl+Shift+V

### Export Options
- **PNG**: For presentations and documents
- **SVG**: For high-quality scalable graphics
- **PDF**: Via browser print from Mermaid Live

---

## Diagram Legend

| Symbol | Meaning |
|--------|---------|
| 🎨 | Frontend/UI |
| 🌐 | API/Network |
| 🧠 | Business Logic |
| 🤖 | AI/Agent |
| 🔮 | AI Model (Gemini) |
| 🛠️ | Tools |
| 🔌 | Integration (MCP) |
| 💾 | Data Storage |
| 📊 | Analytics/Observability |
| 🛡️ | Security |
| 🔐 | Authentication/Keys |
| ⚡ | Action/Process |
| 📚 | Knowledge Base |
| 📄 | Document Processing |
| ⚖️ | Business Rules |
| ☁️ | Cloud Service |
| 🚀 | Deployment |
| 👤 | User/Actor |

---

**Generated for FinnacleDesk v1.0.0**  
**Last Updated**: 2024
