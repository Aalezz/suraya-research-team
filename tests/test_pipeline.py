"""Run the whole pipeline with the real Anthropic SDK against a local stand-in server."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx
import pytest
from anthropic import AsyncAnthropic
from fastapi.testclient import TestClient

import server
from agents import wikipedia
from agents.base import BaseAgent


def reply(text, stop_reason="end_turn", url=None):
    citation = {"type": "web_search_result_location", "url": url, "title": "Example source",
                "encrypted_index": "x", "cited_text": "text"}
    events = [
        {"type": "message_start", "message": {"id": "m", "type": "message", "role": "assistant", "model": "m",
         "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": "", "citations": []}},
        *([{"type": "content_block_delta", "index": 0, "delta": {"type": "citations_delta", "citation": citation}}]
          if url else []),
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": stop_reason, "stop_sequence": None},
         "usage": {"output_tokens": 2}},
        {"type": "message_stop"},
    ]
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


@pytest.fixture
def claude(monkeypatch):
    requests, replies = [], []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(200 if replies else 400)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(replies.pop(0) if replies else b"{}")

        def log_message(self, *args):
            pass

    http = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    original = BaseAgent.__init__

    def connect(self, name, prompt, client=None):
        local = AsyncAnthropic(api_key="test", base_url=f"http://127.0.0.1:{http.server_port}", max_retries=0)
        original(self, name, prompt, local)

    monkeypatch.setattr(BaseAgent, "__init__", connect)
    yield requests, replies
    http.shutdown()


def research(topic="solar power"):
    response = TestClient(server.app).post("/research", json={"topic": topic})
    return [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]


def test_scout_searches_and_later_agents_receive_its_findings(claude):
    requests, replies = claude
    replies += [reply("scout facts", url="https://example.org/a"), reply("analyst notes"), reply("final report")]
    events = research()

    assert [e["text"] for e in events if e["type"] == "chunk"] == ["scout facts", "analyst notes", "final report"]
    assert [e["sources"] for e in events if e["type"] == "sources"] == [
        [{"url": "https://example.org/a", "title": "Example source"}]
    ]
    assert [bool(r.get("tools")) for r in requests] == [True, False, False]
    assert "scout facts" in requests[1]["messages"][0]["content"]
    assert "analyst notes" in requests[2]["messages"][0]["content"]
    assert events[-1]["type"] == "done"


def test_paused_search_is_continued(claude):
    requests, replies = claude
    replies += [reply("first half", "pause_turn"), reply(" second half"), reply("a"), reply("w")]
    events = research()
    assert "".join(e["text"] for e in events if e.get("agent") == "scout" and e["type"] == "chunk") == (
        "first half second half"
    )
    assert requests[1]["messages"][1]["role"] == "assistant"


def test_free_mode_reads_wikipedia_instead_of_searching_the_web(claude, monkeypatch):
    requests, replies = claude
    pages = [
        {"index": 2, "title": "Second", "fullurl": "https://en.wikipedia.org/wiki/Second", "extract": "second text"},
        {"index": 1, "title": "First", "fullurl": "https://en.wikipedia.org/wiki/First", "extract": "first text"},
        {"index": 3, "title": "Empty", "fullurl": "https://en.wikipedia.org/wiki/Empty"},
    ]
    seen = []

    def answer(request):
        seen.append(request.url)
        return httpx.Response(200, json={"query": {"pages": pages}})

    client = httpx.AsyncClient
    monkeypatch.setenv("SEARCH", "wikipedia")
    monkeypatch.setattr(wikipedia.httpx, "AsyncClient", lambda **o: client(transport=httpx.MockTransport(answer), **o))
    replies += [reply("scout facts"), reply("analyst notes"), reply("final report")]
    events = research("الطاقة الشمسية")

    assert seen[0].host == "ar.wikipedia.org"
    assert [[s["title"] for s in e["sources"]] for e in events if e["type"] == "sources"] == [["First", "Second"]]
    assert "tools" not in requests[0]
    prompt = requests[0]["messages"][0]["content"]
    assert prompt.index("first text") < prompt.index("second text")


def test_failure_reaches_the_browser_without_details(claude):
    events = research()
    assert events[-1]["type"] == "error"
    assert "400" not in events[-1]["message"]


def test_empty_topic_is_rejected():
    assert TestClient(server.app).post("/research", json={"topic": ""}).status_code == 422
