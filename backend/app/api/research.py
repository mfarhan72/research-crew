import asyncio
import json
import re
import uuid
from datetime import datetime, timezone
from threading import Thread

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.config import settings
from app.models import ResearchMode, ResearchResult

router = APIRouter()

# In-memory result store — last N research runs
_results: dict[str, dict] = {}


def _extract_urls(text: str) -> list[str]:
    urls = re.findall(r"https?://[^\s\)\]\>\"']+", text)
    return list(dict.fromkeys(urls))[:20]


def _make_callbacks(event_queue: asyncio.Queue, loop: asyncio.AbstractEventLoop):
    def step_callback(output):
        try:
            try:
                from langchain_core.agents import AgentAction, AgentFinish

                if isinstance(output, AgentAction):
                    event = {
                        "type": "tool_use",
                        "tool": output.tool,
                        "input": str(output.tool_input)[:300],
                    }
                elif isinstance(output, AgentFinish):
                    content = str(output.return_values.get("output", ""))
                    event = {"type": "agent_output", "content": content[:2000]}
                else:
                    content = str(output)
                    if len(content) < 20:
                        return
                    event = {"type": "agent_output", "content": content[:2000]}
            except ImportError:
                content = str(output)
                if len(content) < 20:
                    return
                event = {"type": "agent_output", "content": content[:2000]}

            asyncio.run_coroutine_threadsafe(event_queue.put(event), loop)
        except Exception:
            pass

    def task_callback(output):
        try:
            content = output.raw if hasattr(output, "raw") else str(output)
            event = {"type": "task_complete", "content": str(content)[:600]}
            asyncio.run_coroutine_threadsafe(event_queue.put(event), loop)
        except Exception:
            pass

    return step_callback, task_callback


@router.get("/stream")
async def stream_research(
    query: str = Query(..., min_length=2, max_length=500),
    mode: ResearchMode = Query(default=ResearchMode.COMPANY),
):
    research_id = str(uuid.uuid4())
    event_queue: asyncio.Queue = asyncio.Queue()
    loop = asyncio.get_event_loop()
    step_cb, task_cb = _make_callbacks(event_queue, loop)

    def run_crew():
        try:
            if mode == ResearchMode.COMPANY:
                from app.crews.company_crew import run_company_research

                result = run_company_research(query, step_cb, task_cb)
            else:
                from app.crews.market_crew import run_market_analysis

                result = run_market_analysis(query, step_cb, task_cb)

            report_text = result.raw if hasattr(result, "raw") else str(result)
            sources = _extract_urls(report_text)

            record: dict = {
                "id": research_id,
                "query": query,
                "mode": mode.value,
                "report": report_text,
                "sources": sources,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            _results[research_id] = record
            # Evict oldest entries beyond limit
            while len(_results) > settings.max_research_history:
                _results.pop(next(iter(_results)))

            asyncio.run_coroutine_threadsafe(
                event_queue.put(
                    {
                        "type": "report_ready",
                        "id": research_id,
                        "report": report_text,
                        "sources": sources,
                    }
                ),
                loop,
            )
        except Exception as exc:
            asyncio.run_coroutine_threadsafe(
                event_queue.put({"type": "error", "message": str(exc)}),
                loop,
            )
        finally:
            asyncio.run_coroutine_threadsafe(
                event_queue.put({"type": "done"}), loop
            )

    Thread(target=run_crew, daemon=True).start()

    async def event_generator():
        yield (
            "data: "
            + json.dumps(
                {
                    "type": "research_start",
                    "id": research_id,
                    "query": query,
                    "mode": mode.value,
                }
            )
            + "\n\n"
        )
        while True:
            try:
                event = await asyncio.wait_for(event_queue.get(), timeout=180.0)
                yield f"data: {json.dumps(event)}\n\n"
                if event.get("type") in ("done", "error"):
                    break
            except asyncio.TimeoutError:
                yield f"data: {json.dumps({'type': 'heartbeat'})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/history")
async def get_history():
    return list(reversed(list(_results.values())))


@router.get("/{research_id}/result", response_model=ResearchResult)
async def get_result(research_id: str):
    record = _results.get(research_id)
    if not record:
        raise HTTPException(status_code=404, detail="Research result not found")
    return record
