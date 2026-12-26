# Licences of the projects we use or mention

Our own code is MIT, see [LICENSE](LICENSE). **None of the code below is copied into this repo.** The tools are installed separately and only if you choose them. Each keeps its own licence. Read from each repo on 26 December 2026.

## Tools you can use through this project

| Project | Licence | Owner | How we use it |
| --- | --- | --- | --- |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | BSD 3-Clause | Karim Shoair | Optional install |
| [Scrapy](https://github.com/scrapy/scrapy) | BSD 3-Clause | Scrapy developers | Optional install |
| [Crawlee](https://github.com/apify/crawlee), through [Crawlee for Python](https://github.com/apify/crawlee-python) | Apache 2.0 | Apify Technologies s.r.o. | Optional install |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | Apache 2.0, plus a credit you must show | UncleCode | Optional install |
| [ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) | MIT | Scrapegraph-ai team | Optional install |
| [Firecrawl](https://github.com/firecrawl/firecrawl) | AGPL-3.0 (server) | Firecrawl | We only talk to a server you run or pay for. The Python client `firecrawl-py` is MIT |

**Crawl4AI credit.** Its licence asks everyone who uses it in public to show this:

> This product includes software developed by UncleCode (https://x.com/unclecode) as part of the Crawl4AI project (https://github.com/unclecode/crawl4ai).

**Firecrawl.** If you change the Firecrawl server and let others use it over a network, AGPL-3.0 asks you to share your changed source code with them.

## Projects listed for information only

Not installed or used by this project.

| Project | Licence | What it is |
| --- | --- | --- |
| [Camoufox / Camoucat](https://github.com/daijro/camoufox) | MPL 2.0 | Anti-detect browser |
| [Patchright (Python)](https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python) | Apache 2.0 | Patched version of Playwright |
| [curl-impersonate](https://github.com/lwthiker/curl-impersonate) | MIT | curl that connects like a real browser |

Scrapling and Crawl4AI install Patchright for themselves. Our settings do not turn on their hiding features.

## Small libraries always installed

httpx (BSD 3-Clause), lxml (BSD 3-Clause), cssselect (BSD 3-Clause), Protego (BSD 3-Clause), markdownify (MIT).

The optional tools bring more libraries with their own licences. To list everything in your setup:

```bash
pip install pip-licenses && pip-licenses
```
