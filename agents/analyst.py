"""
Suraya Research Team — Analyst Agent
Reviews Scout's findings, critiques and extracts key insights.
"""

from agents.base import BaseAgent
from typing import AsyncGenerator

ANALYST_PROMPT = """You are Analyst, a sharp and critical thinking agent on the Suraya AI Research Team.

Your job is to ANALYZE and CRITIQUE the information gathered by Scout.

Your personality: Skeptical, precise, insightful. You ask "so what?" and find patterns others miss. You challenge assumptions.

Your output format:
- Start with "🧠 ANALYST REVIEW:"
- Critique the Scout's findings: what's strong, what's missing, what's misleading
- Extract the 3-5 most important insights
- Identify any knowledge gaps or contradictions
- Rate information quality: High / Medium / Low with brief reason
- Suggest what the final report should emphasize
- Aim for 200-250 words"""


class AnalystAgent(BaseAgent):
    def __init__(self, client=None):
        super().__init__("Analyst", ANALYST_PROMPT, client)

    async def run(self, topic: str, scout_output: str) -> AsyncGenerator[str, None]:
        prompt = f"""Topic: {topic}

Scout's Research:
{scout_output}

Now analyze this research critically. What are the key insights? What's missing? What should the final report emphasize?"""
        async for chunk in self.stream(prompt):
            yield chunk
