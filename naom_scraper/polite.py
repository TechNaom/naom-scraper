"""Rules every engine follows: ask robots.txt, go slowly, stop when refused."""
from __future__ import annotations

import re
import threading
import time
from urllib.parse import urlsplit

import httpx
from protego import Protego

from .errors import Blocked, NotAllowed, ScrapeError

USER_AGENT = "naom-scraper/0.1 (+https://github.com/TechNaom/naom-scraper)"
REFUSED = {401, 403, 407, 429, 451, 503}
CHECK_PAGE = re.compile(
    r"<title>\s*(just a moment|attention required|access denied|verify you are human|robot check)"
    r"|cf-challenge|px-captcha|challenge-platform/h/",
    re.I,
)

_robots: dict[str, Protego | None] = {}
_next_time: dict[str, float] = {}
_lock = threading.Lock()


def origin(url: str) -> str:
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.netloc:
        raise ScrapeError(f"Not a web address: {url}")
    return f"{p.scheme}://{p.netloc}"


def _rules(url: str) -> Protego | None:
    """The site's robots.txt. None means it could not be read, so nothing is allowed."""
    site = origin(url)
    if site not in _robots:
        try:
            r = httpx.get(site + "/robots.txt", headers={"User-Agent": USER_AGENT}, timeout=15, follow_redirects=True)
        except httpx.HTTPError:
            return None  # not remembered, so the next call tries again
        if r.status_code >= 500:
            return None
        _robots[site] = Protego.parse(r.text if r.status_code < 400 else "")
    return _robots[site]


def check_robots(url: str) -> None:
    rules = _rules(url)
    if rules is None:
        raise NotAllowed(f"Could not read robots.txt for {origin(url)}, so not continuing.")
    if not rules.can_fetch(url, USER_AGENT):
        raise NotAllowed(f"robots.txt does not allow {url}")


def wait_turn(url: str, delay: float) -> None:
    """Leave a gap between requests to the same site. A longer Crawl-delay in robots.txt wins."""
    site = origin(url)
    rules = _robots.get(site)
    gap = max(delay, float(rules.crawl_delay(USER_AGENT) or 0) if rules else 0)
    with _lock:
        now = time.monotonic()
        start = max(now, _next_time.get(site, 0))
        _next_time[site] = start + gap
    time.sleep(max(0, start - now))


def check_refused(url: str, status: int | None, html: str) -> None:
    if status in REFUSED:
        raise Blocked(f"{url} answered {status}. The site does not want this request, so we stopped.")
    if CHECK_PAGE.search(html[:20000]):
        raise Blocked(f"{url} showed a human check page, so we stopped.")
    if status and status >= 400:
        raise ScrapeError(f"{url} answered {status}")


def forget() -> None:
    _robots.clear()
    _next_time.clear()
