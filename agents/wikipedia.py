"""Free search for running without an API key: the opening text of the best matching Wikipedia articles."""
import re

import httpx

API = "https://{language}.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "suraya-research-team (https://github.com/Aalezz/suraya-research-team)"}
MAX_TEXT = 2500


async def search(topic: str, count: int = 5) -> list[dict]:
    """Return [{"title", "url", "text"}], best match first, in Arabic or English depending on the topic."""
    language = "ar" if re.search(r"[\u0621-\u064A]", topic) else "en"
    parameters = {
        "action": "query", "format": "json", "formatversion": 2, "generator": "search", "gsrsearch": topic,
        "gsrlimit": count, "prop": "extracts|info", "inprop": "url", "exintro": 1, "explaintext": 1, "exlimit": "max",
    }
    async with httpx.AsyncClient(headers=HEADERS, timeout=20) as client:
        response = await client.get(API.format(language=language), params=parameters)
    pages = response.raise_for_status().json().get("query", {}).get("pages", [])
    return [
        {"title": page["title"], "url": page["fullurl"], "text": page["extract"][:MAX_TEXT]}
        for page in sorted(pages, key=lambda page: page["index"])
        if page.get("extract")
    ]
