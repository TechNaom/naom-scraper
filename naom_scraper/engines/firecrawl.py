import os

from ..errors import EngineMissing, ScrapeError
from . import missing


def get(url, user_agent, timeout):
    try:
        from firecrawl import Firecrawl
    except ImportError as e:
        raise missing("firecrawl") from e
    server, key = os.environ.get("FIRECRAWL_API_URL"), os.environ.get("FIRECRAWL_API_KEY")
    if not server and not key:
        raise EngineMissing("Set FIRECRAWL_API_URL for your own server, or FIRECRAWL_API_KEY for the cloud service.")
    app = Firecrawl(api_key=key or "self-hosted", api_url=server or "https://api.firecrawl.dev")
    try:
        r = app.scrape(url, formats=["rawHtml"], headers={"User-Agent": user_agent}, proxy="basic",
                       timeout=int(timeout * 1000), max_age=0)
    except Exception as e:
        raise ScrapeError(f"Firecrawl could not open {url}: {e}") from e
    m = r.metadata
    return getattr(m, "status_code", None), r.raw_html or "", getattr(m, "url", None) or url
