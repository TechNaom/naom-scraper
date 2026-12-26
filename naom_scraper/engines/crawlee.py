import sys
from importlib.util import find_spec


def get(url, user_agent, timeout):
    from . import _worker, missing

    if not find_spec("crawlee"):
        raise missing("crawlee")
    return _worker.run("crawlee", url, user_agent, timeout)


async def _main(url, user_agent, timeout, path):
    from datetime import timedelta

    from crawlee.crawlers import HttpCrawler
    from crawlee.http_clients import HttpxHttpClient
    from crawlee.storage_clients import MemoryStorageClient

    from naom_scraper.engines._worker import save

    c = HttpCrawler(
        # plain headers with our own name, not a made-up browser
        http_client=HttpxHttpClient(header_generator=None, headers={"User-Agent": user_agent}),
        storage_client=MemoryStorageClient(), max_request_retries=1, max_requests_per_crawl=1,
        retry_on_blocked=False, use_session_pool=False, configure_logging=False,
        request_handler_timeout=timedelta(seconds=float(timeout)),
        ignore_http_error_status_codes=list(range(400, 600)),
    )

    @c.router.default_handler
    async def handle(ctx):
        body = await ctx.http_response.read()
        save(path, status=ctx.http_response.status_code, html=body.decode("utf-8", "replace"),
             url=ctx.request.loaded_url or ctx.request.url)

    @c.failed_request_handler
    async def failed(ctx, error):
        save(path, error=str(error) or type(error).__name__)

    await c.run([url])


if __name__ == "__main__":
    import asyncio

    asyncio.run(_main(*sys.argv[1:5]))
