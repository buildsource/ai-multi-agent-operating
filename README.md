# AI Multi-Agent Operating System

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![Python](https://img.shields.io/badge/python-3.12+-green)
![Next.js](https://img.shields.io/badge/next.js-14-black)
![License](https://img.shields.io/badge/license-MIT-orange)

**AI Multi-Agent OS** is a next-generation open-source platform for orchestrating, managing, and observing AI agents at scale. It provides a production-grade runtime for multi-agent collaboration, workflow automation, memory systems, RAG pipelines, and real-time observability.

> Built for AI infrastructure engineers who need a professional operating system for autonomous agents.

---

## Architecture

```
ai-multi-agent-os/
├── backend/           # Python FastAPI backend
│   ├── app/
│   │   ├── api/           # REST API routes
│   │   ├── agents/        # Agent system (base, registry, specialized)
│   │   ├── orchestrator/  # LangGraph-based agent orchestration
│   │   ├── runtime/       # Agent runtime & LLM client
│   │   ├── memory/        # Multi-tier memory system
│   │   ├── workflows/     # Workflow engine & builder
│   │   ├── tools/         # Tool registry & built-in tools
│   │   ├── rag/           # RAG pipeline with hybrid search
│   │   ├── websocket/     # Real-time WebSocket manager
│   │   ├── events/        # Event-driven architecture
│   │   ├── queues/        # Async task queues
│   │   ├── observability/ # Tracing, metrics, monitoring
│   │   ├── analytics/     # Usage analytics & tracking
│   │   └── core/          # Config, security, logging
│   ├── alembic/           # Database migrations
│   └── tests/             # Test suite
├── frontend/          # Next.js 14 dashboard
│   ├── app/              # App Router pages
│   ├── components/       # React components
│   │   ├── ui/           # shadcn/ui components
│   │   ├── chat/         # Multi-agent chat interface
│   │   ├── dashboard/    # Dashboard layouts
│   │   ├── workflow/     # Workflow visualizer
│   │   └── analytics/    # Analytics panels
│   ├── stores/           # Zustand state management
│   ├── hooks/            # React Query hooks
│   └── websocket/        # WebSocket client
├── docker/            # Docker configurations
├── infrastructure/    # Kubernetes & Terraform
├── packages/          # SDK packages
└── scripts/           # Development scripts
```

---

## Tech Stack

### Backend

| Technology | Purpose |
|------------|---------|
| Python 3.12+ | Runtime |
| FastAPI | REST API framework |
| AsyncIO + WebSockets | Real-time communication |
| Pydantic v2 | Data validation |
| SQLAlchemy 2.0 + asyncpg | Database ORM |
| PostgreSQL + pgvector | Vector database |
| Redis | Caching, queues, pub/sub |
| Celery | Async task queue |
| LangGraph | Agent orchestration graphs |
| Ollama + Qwen3 | Local LLM inference |
| OpenAI | Cloud LLM fallback |
| Prometheus | Metrics collection |
| OpenTelemetry | Distributed tracing |

### Frontend

| Technology | Purpose |
|------------|---------|
| Next.js 14 (App Router) | React framework |
| TypeScript | Type safety |
| TailwindCSS | Utility-first styling |
| shadcn/ui | Component library |
| Zustand | State management |
| React Query | Server state & caching |
| Framer Motion | Animations |
| ReactFlow | Workflow builder |
| Recharts | Analytics charts |

---

## Features

### Agent System
- **Agent Registry** — Dynamic registration and discovery of agents
- **Specialized Agents** — CTO, Research, Support, Workflow, Memory agents
- **Agent State Machine** — Lifecycle management with pause/resume/recovery
- **Multi-Agent Collaboration** — Parallel execution and context sharing

### Orchestration
- **LangGraph Workflows** — Graph-based task decomposition
- **Task Routing** — Intelligent agent selection and task assignment
- **Model Routing** — Local/cloud model selection with fallback
- **Parallel Execution** — Concurrent task processing

### Memory System
- **Short-term Memory** — Session-scoped context
- **Long-term Memory** — Persistent knowledge base
- **Semantic Memory** — Vector-based similarity search
- **Episodic Memory** — Task and interaction history
- **Memory Consolidation** — Importance-based retention

### Tool System
- **Tool Registry** — Type-safe tool definitions with schemas
- **Built-in Tools** — Web search, file I/O, code execution, HTTP requests
- **Dynamic Tool Generation** — Auto-generate tools from OpenAPI specs
- **MCP Compatibility** — Model Context Protocol integration

### RAG Pipeline
- **Document Processing** — PDF, DOCX, TXT, CSV, Markdown, JSON
- **Intelligent Chunking** — Configurable chunk size and overlap
- **Hybrid Search** — Semantic + keyword retrieval
- **pgvector Indexing** — Efficient vector similarity search
- **Semantic Cache** — Avoid redundant LLM calls

### Workflow Engine
- **Visual Workflow Builder** — Drag-and-drop node editor
- **Agent Nodes** — Execute tasks with specific agents
- **Tool Nodes** — Call registered tools
- **Condition Nodes** — Branching logic
- **Trigger Nodes** — Event-driven execution

### Observability
- **Distributed Tracing** — End-to-end execution traces
- **Token Tracking** — Per-agent and per-workflow token usage
- **Cost Analytics** — LLM cost estimation and tracking
- **Latency Monitoring** — P50/P95/P99 latency metrics
- **Prometheus Metrics** — Standard metrics endpoint
- **Structured Logging** — JSON-format logs via structlog

### Security
- **JWT Authentication** — Token-based auth
- **RBAC** — Role-based access control
- **Rate Limiting** — API rate protection
- **Audit Logging** — Full action audit trail
- **API Validation** — Pydantic schema validation

---

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- Docker & Docker Compose
- Ollama (optional, for local models)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/ai-multi-agent-os.git
cd ai-multi-agent-os

# Setup using Make
make install

# Or manually:
# Backend
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1
pip install -r requirements/dev.txt

# Frontend
cd ../frontend
npm install

# Environment configuration
cd ..
cp .env.example .env
# Edit .env with your configuration
```

### Running with Docker

```bash
# Start all services
docker compose up -d

# Run database migrations
docker compose exec backend alembic upgrade head

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Local Development

```bash
# Start infrastructure (PostgreSQL + Redis)
docker compose up -d postgres redis

# Run database migrations
cd backend && alembic upgrade head

# Start backend
make dev-backend

# In another terminal, start frontend
make dev-frontend
```

---

## API Overview

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/auth/login` | User authentication |
| `POST /api/v1/auth/register` | User registration |
| `GET /api/v1/agents` | List all agents |
| `POST /api/v1/agents` | Create new agent |
| `GET /api/v1/agents/{id}` | Get agent details |
| `POST /api/v1/agents/{id}/execute` | Execute agent task |
| `GET /api/v1/sessions` | List sessions |
| `POST /api/v1/sessions` | Create session |
| `GET /api/v1/messages/session/{id}` | Get session messages |
| `POST /api/v1/messages/session/{id}` | Send message |
| `GET /api/v1/workflows` | List workflows |
| `POST /api/v1/workflows` | Create workflow |
| `GET /api/v1/tools` | List available tools |
| `GET /api/v1/memory` | Query memory |
| `POST /api/v1/memory` | Store memory |
| `POST /api/v1/rag/upload` | Upload document |
| `POST /api/v1/rag/search` | Search documents |
| `GET /api/v1/analytics/dashboard` | Dashboard analytics |
| `GET /api/v1/observability/traces` | Execution traces |
| `GET /api/v1/observability/health` | System health |
| `GET /health` | Health check |
| `GET /metrics` | Prometheus metrics |

---

## Agent Types

| Agent | Description |
|-------|-------------|
| **CTO Agent** | Software architecture, code review, debugging, performance analysis |
| **Research Agent** | Information analysis, research, data consolidation, complex reasoning |
| **Support Agent** | Technical support, FAQ, ticket analysis, intelligent customer service |
| **Workflow Agent** | Pipeline execution, automations, chained workflows, task coordination |
| **Memory Agent** | Memory management, contextual retrieval, vector memory organization |
| **Custom Agent** | User-defined agents with custom prompts and configurations |

---

## Workflow Examples

### Simple Agent Task
```json
{
  "name": "Code Review Pipeline",
  "definition": {
    "nodes": [
      {"id": "1", "type": "agent", "label": "CTO Review", "config": {"agent_id": "cto-agent", "task": "Review this pull request"}},
      {"id": "2", "type": "tool", "label": "Store Result", "config": {"tool": "store_memory", "params": {"memory_type": "review"}}}
    ],
    "edges": [
      {"id": "e1", "source": "1", "target": "2"}
    ]
  }
}
```

### Multi-Agent Research
```json
{
  "name": "Market Research",
  "definition": {
    "nodes": [
      {"id": "1", "type": "agent", "label": "Research", "config": {"agent_id": "research-agent", "task": "Research market trends"}},
      {"id": "2", "type": "agent", "label": "Analyze", "config": {"agent_id": "cto-agent", "task": "Analyze findings"}},
      {"id": "3", "type": "tool", "label": "Save Report", "config": {"tool": "rag_search", "params": {}}}
    ],
    "edges": [
      {"id": "e1", "source": "1", "target": "2"},
      {"id": "e2", "source": "2", "target": "3"}
    ]
  }
}
```

---

## Configuration

Key environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@localhost:5432/ai_os` | Database connection |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `qwen3:latest` | Local LLM model |
| `SECRET_KEY` | — | JWT signing secret |
| `VECTOR_DIMENSION` | `768` | Embedding vector dimension |

---

## Advanced Features

### Distributed Agent Mesh
Event-driven agent communication using Redis Streams. Agents discover each other, share events, and collaborate across distributed nodes.

### Semantic Cache Layer
Intelligent caching that avoids redundant LLM calls by computing semantic similarity between queries before dispatching to the model.

### MCP Compatibility
Full support for the Model Context Protocol, allowing consumption of MCP servers and registration of MCP tools.

### Dynamic Tool Generation
Auto-generate tool wrappers from OpenAPI specs, creating seamless integrations with external APIs.

### Agent Marketplace Architecture
Plugin-based agent system supporting dynamic registration, versioning, and sharing of agents across the platform.

---

## Observability

The platform provides enterprise-grade observability:

- **Trace Viewer** — End-to-end execution traces with span hierarchy
- **Token Dashboard** — Real-time token consumption per agent/model
- **Cost Analyzer** — LLM cost estimation and optimization
- **Latency Monitor** — P50/P95/P99 latency tracking
- **Health Dashboard** — System component health status
- **Prometheus Integration** — Standard `/metrics` endpoint

---

## Development

```bash
# Run tests
cd backend && pytest -v

# Lint code
cd backend && ruff check .
cd backend && mypy app --ignore-missing-imports

# Create database migration
cd backend && alembic revision --autogenerate -m "description"

# Apply migrations
cd backend && alembic upgrade head
```

---

## Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

MIT License. See [LICENSE](LICENSE) for more information.

---

## Roadmap

- [x] Core agent system with specialized agents
- [x] LangGraph-based orchestration
- [x] Multi-tier memory system
- [x] Tool registry with built-in tools
- [x] RAG pipeline with hybrid search
- [x] Workflow engine and visual builder
- [x] Real-time WebSocket communication
- [x] Enterprise observability stack
- [ ] Distributed agent mesh
- [ ] Voice agent infrastructure
- [ ] TypeScript and Python SDKs
- [ ] Kubernetes operator
- [ ] Agent marketplace
- [ ] Dynamic tool generation
- [ ] AI sandbox runtime

---

<p align="center">Built with ❤️ for the AI engineering community</p>
