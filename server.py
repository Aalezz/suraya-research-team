"""
Suraya Research Team — FastAPI Backend
Streams multi-agent research pipeline to the browser
"""

from dotenv import load_dotenv
load_dotenv(encoding="utf-8")

import asyncio
import json
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from agents.scout import ScoutAgent
from agents.analyst import AnalystAgent
from agents.writer import WriterAgent

app = FastAPI(title="Suraya Research Team")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


class ResearchRequest(BaseModel):
    topic: str


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/research")
async def research(request: ResearchRequest):
    """Stream the multi-agent research pipeline as SSE events."""

    async def event_stream():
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
        yield _event("agent_done", {"agent": "scout"})

        await asyncio.sleep(0.5)

        # --- ANALYST ---
        yield _event("agent_start", {"agent": "analyst", "name": "Analyst", "emoji": "🧠"})
        analyst_output = ""
        async for chunk in analyst.run(topic, scout_output):
            analyst_output += chunk
            yield _event("chunk", {"agent": "analyst", "text": chunk})
        yield _event("agent_done", {"agent": "analyst"})

        await asyncio.sleep(0.5)

        # --- WRITER ---
        yield _event("agent_start", {"agent": "writer", "name": "Writer", "emoji": "✍️"})
        writer_output = ""
        async for chunk in writer.run(topic, scout_output, analyst_output):
            writer_output += chunk
            yield _event("chunk", {"agent": "writer", "text": chunk})
        yield _event("agent_done", {"agent": "writer"})

        yield _event("done", {"message": "Research complete!"})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


def _event(event_type: str, data: dict) -> str:
    return f"data: {json.dumps({'type': event_type, **data})}\n\n"


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
