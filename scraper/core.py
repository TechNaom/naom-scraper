from __future__ import annotations

from collections import deque
from importlib import import_module
from urllib.parse import urlsplit

from . import convert, polite
from .errors import NotAllowed, ScrapeError
from .models import Page

# name: (needs, what it is good for)
ENGINES = {
    "http": (None, "Simple pages. Fast, always available"),
    "scrapling": ("scrapling", "Simple pages, through Scrapling"),
    "scrapy": ("scrapy", "Simple pages, through Scrapy's downloader"),
    "crawlee": ("crawlee", "Simple pages, through Crawlee for Python"),
    "crawl4ai": ("crawl4ai", "Pages built with JavaScript. Opens a real browser"),
    "firecrawl": ("firecrawl", "Your own Firecrawl server or its cloud service"),
}


def engines() -> dict[str, dict]:
    from importlib.util import find_spec

    return {
        n: {"installed": need is None or find_spec(need) is not None, "good_for": about}
        for n, (need, about) in ENGINES.items()
    }


def scrape(
    url: str,
    engine: str = "http",
    fields: dict[str, str] | None = None,
    each: str | None = None,
    ask: str | None = None,
    delay: float = 1.0,
    timeout: float = 30.0,
    robots: bool = True,
) -> Page:
    """Get one page as Markdown, links and, if asked, picked fields.

    fields: names and CSS selectors, for example {"price": ".price", "link": "a@href"}
    each:   CSS selector of the block that repeats, to get a list of records
    ask:    say what you want in words. Uses ScrapeGraphAI and an AI model
    robots: follow the site's robots.txt. Turn off for your own site or when you have permission
    """
    if engine not in ENGINES:
        raise ScrapeError(f"Unknown engine '{engine}'. Choose from: {', '.join(ENGINES)}")
    polite.origin(url)  # stops here if it is not a web address
    if robots:
        polite.check_robots(url)
    polite.wait_turn(url, delay)
    status, html, final = import_module(f".engines.{engine}", __package__).get(url, polite.USER_AGENT, timeout)
    polite.check_refused(final, status, html)
    if robots and polite.origin(final) != polite.origin(url):
        polite.check_robots(final)  # we were sent to another site, so its rules count too
    page = Page(
        url=final, html=html, status=status, engine=engine,
        title=convert.title(html), markdown=convert.to_markdown(html), links=convert.links(html, final),
        images=convert.images(html, final),
    )
    if fields:
        page.data = convert.pick(html, fields, each)
    if ask:
        from .engines import ai

        page.data = ai.ask(ask, page.markdown)
    return page


def crawl(url: str, max_pages: int = 20, on_skip=None, **options):
    """Follow links inside one site, one page at a time. Yields each Page."""
    host = urlsplit(url).netloc
    queue, seen, done = deque([url]), {url}, 0
    while queue and done < max_pages:
        u = queue.popleft()
        try:
            page = scrape(u, **options)
        except NotAllowed as e:
            if on_skip:
                on_skip(u, e)
            continue
        except ScrapeError as e:
            if e.__class__ is not ScrapeError or done == 0 and u == url:
                raise  # refused, or the first page failed: stop
            if on_skip:
                on_skip(u, e)
            continue
        done += 1
        seen.add(page.url)
        yield page
        if urlsplit(page.url).netloc != host:
            continue
        for link in page.links:
            if urlsplit(link).netloc == host and link not in seen:
                seen.add(link)
                queue.append(link)
