import sys
from importlib.util import find_spec


def get(url, user_agent, timeout):
    from . import _worker, missing

    if not find_spec("scrapy"):
        raise missing("scrapy")
    return _worker.run("scrapy", url, user_agent, timeout)


def _main(url, user_agent, timeout, path):
    import scrapy
    from scrapy.crawler import CrawlerProcess

    from naom_scraper.engines._worker import save

    class One(scrapy.Spider):
        name = "one"

        async def start(self):
            yield scrapy.Request(url, callback=self.parse, errback=self.failed, dont_filter=True)

        def parse(self, response):
            save(path, status=response.status, html=response.text, url=response.url)

        def failed(self, failure):
            save(path, error=failure.getErrorMessage())

    p = CrawlerProcess({
        "USER_AGENT": user_agent, "DOWNLOAD_TIMEOUT": float(timeout), "LOG_ENABLED": False, "RETRY_TIMES": 1,
        "HTTPERROR_ALLOW_ALL": True, "ROBOTSTXT_OBEY": False,  # robots.txt was already checked in polite.py
        "TELNETCONSOLE_ENABLED": False,
    })
    p.crawl(One)
    p.start()


if __name__ == "__main__":
    # this folder has files named like the tools, so do not let Python import from it
    import os

    sys.path[:] = [d for d in sys.path if os.path.abspath(d or ".") != os.path.dirname(os.path.abspath(__file__))]
    _main(*sys.argv[1:5])
