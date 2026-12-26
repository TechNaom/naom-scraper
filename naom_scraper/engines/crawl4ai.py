import sys
from importlib.util import find_spec


def get(url, user_agent, timeout):
    from . import _worker, missing

    if not find_spec("crawl4ai"):
        raise missing("crawl4ai")
    return _worker.run("crawl4ai", url, user_agent, timeout)


async def _main(url, user_agent, timeout, path):
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig

    from naom_scraper.engines._worker import save

    browser = BrowserConfig(headless=True, user_agent=user_agent, enable_stealth=False, verbose=False)
    run = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, page_timeout=int(float(timeout) * 1000), verbose=False,
                           magic=False, simulate_user=False)
    async with AsyncWebCrawler(config=browser) as c:
        r = await c.arun(url, config=run)
    if not r.html:
        save(path, error=r.error_message or "empty page")
    else:
        save(path, status=r.status_code, html=r.html, url=r.redirected_url or r.url)


if __name__ == "__main__":
    import asyncio

    asyncio.run(_main(*sys.argv[1:5]))
