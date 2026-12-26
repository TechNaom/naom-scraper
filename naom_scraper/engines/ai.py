"""Ask for data in plain words, using ScrapeGraphAI on text we already have."""
import json
import os

from ..errors import EngineMissing, ScrapeError


def ask(question: str, text: str):
    model = os.environ.get("SCRAPER_AI_MODEL")
    if not model:
        raise EngineMissing("Set SCRAPER_AI_MODEL, for example ollama/llama3.2 or openai/gpt-4o-mini. "
                            "For paid models also set SCRAPER_AI_KEY.")
    try:
        from scrapegraphai.graphs import SmartScraperGraph
    except ImportError as e:
        raise EngineMissing("'ai' is not installed. Run: pip install "
                            "'naom-scraper[ai] @ git+https://github.com/TechNaom/naom-scraper'") from e
    os.environ.setdefault("SCRAPEGRAPHAI_TELEMETRY_ENABLED", "false")
    llm = {"model": model, "temperature": 0}
    if os.environ.get("SCRAPER_AI_KEY"):
        llm["api_key"] = os.environ["SCRAPER_AI_KEY"]
    if os.environ.get("SCRAPER_AI_URL"):
        llm["base_url"] = os.environ["SCRAPER_AI_URL"]
    try:
        out = SmartScraperGraph(prompt=question, source=f"<html><body><pre>{text}</pre></body></html>",
                                config={"llm": llm, "verbose": False, "headless": True}).run()
    except Exception as e:
        raise ScrapeError(f"The AI step failed: {e}") from e
    if isinstance(out, str):
        try:
            return json.loads(out)
        except ValueError:
            pass
    return out
