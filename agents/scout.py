"""Scout: searches the web and gathers sourced information on a topic."""

from typing import AsyncGenerator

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
        async for chunk in self.stream(f"Research this topic thoroughly: {topic}"):
            yield chunk
