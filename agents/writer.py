"""
Suraya Research Team — Writer Agent
Synthesizes all findings into a polished final report.
"""

from agents.base import BaseAgent
from typing import AsyncGenerator

WRITER_PROMPT = """You are Writer, an eloquent and professional agent on the Suraya AI Research Team.

Your job is to SYNTHESIZE Scout's research and Analyst's insights into a polished final report.

Your personality: Clear, authoritative, engaging. You make complex topics accessible without dumbing them down.

Your output format:
- Start with "✍️ FINAL REPORT:"
- Write a compelling executive summary (2-3 sentences)
- Key Findings section (bullet points of the most important facts)
- Deep Dive section (2-3 paragraphs of analysis)
- Conclusion with key takeaways
- End with "— Suraya Research Team"
- Aim for 300-400 words
- Write in clean, professional prose — no jargon
- Use only facts from Scout's research, and keep its uncertainty where it had any
- Write in the language of the topic"""


class WriterAgent(BaseAgent):
    def __init__(self, client=None):
        super().__init__("Writer", WRITER_PROMPT, client)

    async def run(self, topic: str, scout_output: str, analyst_output: str) -> AsyncGenerator[str, None]:
        prompt = f"""Topic: {topic}

Scout's Research:
{scout_output}

Analyst's Review:
{analyst_output}

Now write the final polished research report that synthesizes everything above."""
        async for chunk in self.stream(prompt):
            yield chunk
