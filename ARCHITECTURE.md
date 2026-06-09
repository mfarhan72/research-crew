# ResearchCrew — Architecture

## System Overview

```
Browser (Next.js 14)
      │
      │  GET /api/research/stream?query=...&mode=...
      │  ◄──── Server-Sent Events (real-time agent activity) ────
      │
      ▼
FastAPI Backend (Port 8000)
      │
      │  asyncio.Queue + background Thread
      │
      ▼
CrewAI Orchestrator
      │
      ├─── Company Intelligence Crew ─────────────────────────────┐
      │         Sequential Process                                 │
      │         ┌──────────────────────────────────────────────┐  │
      │         │ Task 1: Research Analyst                      │  │
      │         │   Tools: Tavily Search, Wikipedia             │  │
      │         │              ↓                                │  │
      │         │ Task 2: Financial Intelligence Specialist      │  │
      │         │   Tools: yfinance, Tavily Search              │  │
      │         │              ↓                                │  │
      │         │ Task 3: Market Intelligence Expert            │  │
      │         │   Tools: Tavily Search                        │  │
      │         │              ↓                                │  │
      │         │ Task 4: Content Director                      │  │
      │         │   Tools: (synthesis only)                     │  │
      │         └──────────────────────────────────────────────┘  │
      │                                                            │
      └─── Market Analysis Crew ────────────────────────────────┐ │
                Sequential Process                               │ │
                ┌──────────────────────────────────────────┐    │ │
                │ Task 1: Market Research Specialist        │    │ │
                │   Tools: Tavily Search, Wikipedia         │    │ │
                │              ↓                            │    │ │
                │ Task 2: Competitive Intelligence Analyst  │    │ │
                │   Tools: yfinance, Tavily Search          │    │ │
                │              ↓                            │    │ │
                │ Task 3: Strategic Writer                  │    │ │
                │   Tools: (synthesis only)                 │    │ │
                └──────────────────────────────────────────┘    │ │
```

## Streaming Architecture

The key design challenge: CrewAI's `crew.kickoff()` is synchronous/blocking, but SSE requires an async generator.

**Solution**: Run the crew in a daemon thread; communicate events via `asyncio.Queue`.

```
FastAPI handler (async)          CrewAI thread (sync)
─────────────────────            ───────────────────
event_queue = Queue()   ←────── Thread(target=run_crew).start()
loop = get_event_loop()
                                 crew.kickoff()
                                   step_callback(AgentAction)
asyncio.wait_for(                    asyncio.run_coroutine_threadsafe(
  event_queue.get()     ←────────     event_queue.put(event), loop
)                                  )
yield SSE event
```

**Event types emitted:**
- `research_start` — immediately when stream opens
- `tool_use` — when an agent calls a tool (from `AgentAction`)
- `agent_output` — when an agent produces output (from `AgentFinish`)
- `task_complete` — when a task finishes (from `task_callback`)
- `report_ready` — final report + extracted source URLs
- `heartbeat` — keepalive every 180s timeout cycle
- `done` — stream complete
- `error` — exception occurred

## Frontend State Machine

```
idle
 │
 ├─[submit]─► streaming
 │               │  EventSource.onmessage
 │               │  ├── research_start → set researchId, clear events
 │               │  ├── tool_use       → append to timeline
 │               │  ├── agent_output   → append to timeline
 │               │  ├── task_complete  → append to timeline
 │               │  ├── report_ready   → set report, set sources
 │               │  ├── done           → close EventSource → complete
 │               │  └── error          → set error → error
 │               ▼
 │           complete ──[new search]──► idle
 └─────────────────────────────────────────┘
```

## Data Flow

```
User Input
    │ query: "Apple Inc", mode: "company"
    ▼
GET /api/research/stream?query=Apple+Inc&mode=company
    │
    ├─ Spawn Thread → run_company_research("Apple Inc")
    │
    ├─ SSE: research_start
    │
    ├─ CrewAI Task 1: Research Analyst
    │    ├─ tool_use: tavily_web_search("Apple Inc company overview")
    │    ├─ tool_use: wikipedia_lookup("Apple Inc")
    │    └─ agent_output: "Apple Inc. founded in 1976..."
    │
    ├─ CrewAI Task 2: Financial Analyst  
    │    ├─ tool_use: get_financial_data("AAPL")
    │    └─ agent_output: "Revenue: $383B, Market Cap: $3T..."
    │
    ├─ CrewAI Task 3: Market Expert
    │    ├─ tool_use: tavily_web_search("Apple competitors market share")
    │    └─ agent_output: "Main competitors: Samsung, Google..."
    │
    ├─ CrewAI Task 4: Content Director
    │    └─ agent_output: "# Apple Inc — Intelligence Report..."
    │
    └─ SSE: report_ready (full markdown + source URLs)
```

## Key Design Decisions

| Decision | Rationale |
|---|---|
| CrewAI sequential process | Guarantees each agent has full context from prior tasks |
| SSE over WebSockets | Simpler, unidirectional, works through proxies, no library needed on client |
| GET endpoint for SSE | Native `EventSource` API requires GET — POST SSE needs polyfill |
| Daemon threads | Prevents hanging on server shutdown; crew runs are self-contained |
| In-memory result store | Simplicity for portfolio showcase; replace with Redis/DB for production |
| URL regex for sources | CrewAI agents don't return structured citations — extract from report text |
