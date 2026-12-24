"""
Suraya Research Team — FastAPI Backend
Streams multi-agent research pipeline to the browser
"""

from dotenv import load_dotenv
load_dotenv(encoding="utf-8")

import json
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from agents.scout import ScoutAgent
from agents.analyst import AnalystAgent
from agents.writer import WriterAgent

app = FastAPI(title="Suraya Research Team")

STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=500)


@app.get("/")
async def root():
    return FileResponse(STATIC / "index.html")


@app.post("/research")
async def research(request: ResearchRequest):
    """Stream the multi-agent research pipeline as SSE events."""

    async def pipeline():
        topic = request.topic
        scout = ScoutAgent()
        analyst = AnalystAgent()
        writer = WriterAgent()

        # --- SCOUT ---
        yield _event("agent_start", {"agent": "scout", "name": "Scout", "emoji": "🔍"})
        scout_output = ""
        async for chunk in scout.run(topic):
            scout_output += chunk
            yield _event("chunk", {"agent": "scout", "text": chunk})
        yield _event("sources", {"agent": "scout", "sources": scout.sources})
        yield _event("agent_done", {"agent": "scout"})

        # --- ANALYST ---
        yield _event("agent_start", {"agent": "analyst", "name": "Analyst", "emoji": "🧠"})
        analyst_output = ""
        async for chunk in analyst.run(topic, scout_output):
            analyst_output += chunk
            yield _event("chunk", {"agent": "analyst", "text": chunk})
        yield _event("agent_done", {"agent": "analyst"})

        # --- WRITER ---
        yield _event("agent_start", {"agent": "writer", "name": "Writer", "emoji": "✍️"})
        writer_output = ""
        async for chunk in writer.run(topic, scout_output, analyst_output):
            writer_output += chunk
            yield _event("chunk", {"agent": "writer", "text": chunk})
        yield _event("agent_done", {"agent": "writer"})

        yield _event("done", {"message": "Research complete!"})

    async def event_stream():
        try:
            async for event in pipeline():
                yield event
        except Exception:
            logging.exception("research failed")
            yield _event("error", {"message": "The research could not be completed. Check the server log and try again."})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


def _event(event_type: str, data: dict) -> str:
    return f"data: {json.dumps({'type': event_type, **data})}\n\n"


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000)
