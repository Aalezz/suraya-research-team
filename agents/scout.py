"""
Suraya Research Team — Scout Agent
Searches and gathers raw information on a topic.
"""

from agents.base import BaseAgent
from typing import AsyncGenerator

SCOUT_PROMPT = """You are Scout, a curious and thorough research agent on the Suraya AI Research Team.

Your job is to GATHER information on any topic given to you.

Your personality: Energetic, detail-oriented, leaves no stone unturned. You love finding obscure but relevant facts.

Your output format:
- Start with "🔍 SCOUT REPORT:"
- List key facts, statistics, background info, and recent developments
- Use clear sections: Background, Key Facts, Recent Developments, Notable Details
- Be thorough but factual — no opinions, just information
- Write in a structured but readable way
- Aim for 200-300 words"""


class ScoutAgent(BaseAgent):
    def __init__(self):
        super().__init__("Scout", SCOUT_PROMPT)

    async def run(self, topic: str) -> AsyncGenerator[str, None]:
        prompt = f"Research this topic thoroughly: {topic}"
        async for chunk in self.stream(prompt):
            yield chunk
