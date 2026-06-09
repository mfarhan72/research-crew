# ResearchCrew

**Multi-Agent AI Research Intelligence System** — powered by CrewAI, FastAPI, and Next.js.

ResearchCrew orchestrates specialized AI agents that autonomously research companies and markets using live web search, then synthesize findings into professional intelligence reports — streamed to you in real-time.

![ResearchCrew Demo](docs/demo.gif)

---

## What It Does

Submit a company name (e.g., *"Apple Inc"*) or a market topic (e.g., *"Electric Vehicle industry"*) and watch four specialized agents collaborate:

| Agent | Role | Tools |
|---|---|---|
| Senior Research Analyst | Background research, news, leadership | Tavily Search, Wikipedia |
| Financial Intelligence Specialist | Revenue, market cap, margins, growth | Yahoo Finance, Tavily Search |
| Market Intelligence Expert | Competitors, SWOT, market position | Tavily Search |
| Content Director | Synthesizes all research into report | — |

**Live agent activity streams to the UI** — you see every tool call, agent thought, and task completion in real-time via Server-Sent Events.

**Output**: A structured professional intelligence report with Executive Summary, Financial Snapshot, Competitive Landscape, Risks & Opportunities, and cited Sources.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Orchestration | [CrewAI](https://github.com/joaomdmoura/crewAI) 0.70+ |
| LLM | OpenAI GPT-4o (configurable) |
| Web Search | [Tavily](https://tavily.com) Search API |
| Financial Data | [yfinance](https://github.com/ranaroussi/yfinance) |
| Backend API | FastAPI + Uvicorn |
| Streaming | Server-Sent Events (SSE) |
| Frontend | Next.js 14 (App Router) + TypeScript |
| Styling | Tailwind CSS + shadcn/ui |
| Containerization | Docker + docker-compose |

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- API keys: [OpenAI](https://platform.openai.com) + [Tavily](https://tavily.com)

### 1. Clone and configure

```bash
git clone https://github.com/YOUR_USERNAME/research-crew.git
cd research-crew
cp .env.example .env
# Edit .env and add your API keys
```

### 2. Run with Docker (recommended)

```bash
docker-compose up --build
```

Open [http://localhost:3000](http://localhost:3000)

### 3. Run locally

**Backend:**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
cp .env.example .env        # fill in API keys
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

---

## Project Structure

```
research-crew/
├── backend/
│   ├── app/
│   │   ├── agents/          # CrewAI agent definitions
│   │   ├── crews/           # Crew orchestration (company + market)
│   │   ├── tools/           # Search, finance, Wikipedia tools
│   │   ├── api/             # FastAPI routes (SSE stream + history)
│   │   ├── config.py        # Pydantic settings
│   │   ├── models.py        # Request/response models
│   │   └── main.py          # FastAPI app
│   ├── tests/               # pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js App Router pages
│   │   ├── components/      # React components
│   │   └── lib/             # API client + TypeScript types
│   └── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## API Reference

| Endpoint | Description |
|---|---|
| `GET /api/research/stream?query=...&mode=company\|market` | Start research — SSE stream |
| `GET /api/research/history` | Last 10 research results |
| `GET /api/research/{id}/result` | Fetch a specific result |
| `GET /health` | Health check |

### SSE Event Types

```json
{ "type": "research_start", "id": "uuid", "query": "Apple Inc", "mode": "company" }
{ "type": "tool_use",       "tool": "tavily_web_search", "input": "Apple Inc CEO" }
{ "type": "agent_output",   "content": "Apple was founded in 1976..." }
{ "type": "task_complete",  "content": "Research task summary..." }
{ "type": "report_ready",   "report": "# Apple Inc...", "sources": ["https://..."] }
{ "type": "done" }
```

---

## Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

---

## Extending the System

**Add a new agent**: Create `backend/app/agents/my_agent.py` with a `create_my_agent()` factory function, then wire it into a crew in `backend/app/crews/`.

**Add a new tool**: Create `backend/app/tools/my_tool.py` extending `BaseTool`, then pass it to the relevant agent factory.

**Add a new crew**: Create `backend/app/crews/my_crew.py` with a `run_my_crew()` function, then add a new `ResearchMode` enum value and route it in `research.py`.

---

## License

MIT
