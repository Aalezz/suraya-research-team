"""Base agent: streams a Claude response, optionally with web search."""

import os
from typing import AsyncGenerator

from anthropic import AsyncAnthropic

DEFAULT_MODEL = "claude-sonnet-5-6"
MAX_CONTINUATIONS = 4


class BaseAgent:
    max_searches = 0

    def __init__(self, name: str, system_prompt: str, client: AsyncAnthropic | None = None):
        if client is None and not os.getenv("ANTHROPIC_API_KEY"):
            raise ValueError("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
        self.name = name
        self.system_prompt = system_prompt
        self.client = client or AsyncAnthropic()
        self.model = os.getenv("CLAUDE_MODEL", DEFAULT_MODEL)
        self.sources: list[dict] = []

    async def stream(self, user_message: str) -> AsyncGenerator[str, None]:
        """Yield text as Claude writes it and collect the pages it cites in `self.sources`."""
        messages = [{"role": "user", "content": user_message}]
        options = {}
        if self.max_searches:
            options["tools"] = [
                {"type": "web_search_20250305", "name": "web_search", "max_uses": self.max_searches}
            ]
        for _ in range(MAX_CONTINUATIONS):
            async with self.client.messages.stream(
                model=self.model, max_tokens=2000, system=self.system_prompt, messages=messages, **options
            ) as stream:
                async for text in stream.text_stream:
                    yield text
                response = await stream.get_final_message()
            self._collect_sources(response)
            if response.stop_reason != "pause_turn":
                return
            # A long search turn can pause; sending it back unchanged lets Claude continue.
            messages = [messages[0], {"role": "assistant", "content": response.content}]

    def _collect_sources(self, response) -> None:
        seen = {source["url"] for source in self.sources}
        for block in response.content:
            for citation in getattr(block, "citations", None) or []:
                url = getattr(citation, "url", None)
                if url and url not in seen:
                    seen.add(url)
                    self.sources.append({"url": url, "title": citation.title or url})
