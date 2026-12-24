"""Scout: searches the web and gathers sourced information on a topic."""

import os
from typing import AsyncGenerator

from agents import wikipedia
from agents.base import BaseAgent

SCOUT_PROMPT = """You are Scout, a thorough research agent on the Suraya AI Research Team.

Search the web and GATHER information on the topic you are given.

- Search before you write. Prefer primary and recent sources.
- Report only what the search results support. If something could not be confirmed, say so.
- Start with "🔍 SCOUT REPORT:"
- Use clear sections: Background, Key Facts, Recent Developments, Notable Details
- State facts, not opinions
- Aim for 200-300 words, in the language of the topic"""


class ScoutAgent(BaseAgent):
    max_searches = 5

    def __init__(self, client=None):
        super().__init__("Scout", SCOUT_PROMPT, client)

    async def run(self, topic: str) -> AsyncGenerator[str, None]:
        prompt = f"Research this topic thoroughly: {topic}"
        # Web search is a paid Claude feature. A local model gets Wikipedia articles to read instead.
        if os.getenv("SEARCH", "web") == "wikipedia":
            self.max_searches = 0
            articles = await wikipedia.search(topic)
            if not articles:
                raise LookupError(f"No Wikipedia article found for: {topic}")
            self.sources = [{"url": a["url"], "title": a["title"]} for a in articles]
            text = "\n\n".join(f"### {a['title']}\n{a['text']}" for a in articles)
            prompt += f"\n\nThe search is already done. Use only what these Wikipedia articles say:\n\n{text}"
        async for chunk in self.stream(prompt):
            yield chunk
