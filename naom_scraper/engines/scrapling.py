from ..errors import ScrapeError
from . import missing


def get(url, user_agent, timeout):
    try:
        from scrapling.fetchers import Fetcher
    except ImportError as e:
        raise missing("scrapling") from e
    # Scrapling can pretend to be Chrome. We turn that off and say who we are.
    try:
        r = Fetcher.get(url, impersonate=None, stealthy_headers=False, headers={"User-Agent": user_agent},
                        timeout=timeout, retries=1)
    except Exception as e:
        raise ScrapeError(f"Scrapling could not open {url}: {e}") from e
    return r.status, str(r.html_content), str(r.url)
