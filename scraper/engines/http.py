import httpx

from ..errors import ScrapeError


def get(url, user_agent, timeout):
    try:
        r = httpx.get(url, headers={"User-Agent": user_agent}, timeout=timeout, follow_redirects=True)
    except httpx.HTTPError as e:
        raise ScrapeError(f"Could not open {url}: {e}") from e
    return r.status_code, r.text, str(r.url)
