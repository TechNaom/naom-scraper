<a href="https://github.com/TechNaom"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/TechNaom/TechNaom/main/assets/brand/logo-dark.svg">
  <img src="https://raw.githubusercontent.com/TechNaom/TechNaom/main/assets/brand/logo-light.svg" alt="TechNaom AI R&amp;D Lab" height="44">
</picture></a>

# naom-scraper

**By TechNaom AI R&D Lab**

One simple command to scrape any web page into clean text, tables or images. It works with several open source scraping tools, so you can switch tools without changing your work.

<img src="docs/demo.gif" width="480" alt="A shop page turned into a table with one command, then into clean text">

```bash
pip install "naom-scraper @ git+https://github.com/TechNaom/naom-scraper"
naom-scraper get https://example.com
```

**New to this?** Follow the [step by step guide](docs/HOW-TO-USE.md), made for beginners on Windows and Mac. Or [watch the 28 second video](docs/naom-scraper-demo.mp4).

## What you can do

**Read a page as clean text**

```bash
naom-scraper get https://example.com -o page.md
```

**Make a table from a list on a page**

```bash
naom-scraper get https://books.toscrape.com --each "article.product_pod" --field "name=h3 a@title" --field "price=.price_color" -f csv -o books.csv
```

`--each` is the block that repeats. `--field` is a name and a CSS selector. Add `@` for an attribute, such as `a@href`.

**Save the pictures of a page**

```bash
naom-scraper get https://example.com --images pictures
```

**Read a whole site, up to a limit**

```bash
naom-scraper crawl https://example.com --max-pages 50 -f json -o site.json
```

**Ask in plain words** (needs an AI model, a free local one works)

```bash
export SCRAPER_AI_MODEL=ollama/llama3.2        # Windows PowerShell: $env:SCRAPER_AI_MODEL="ollama/llama3.2"
naom-scraper get https://example.com --ask "List every product with its price"
```

**From Python**

```python
from naom_scraper import scrape, crawl

page = scrape("https://example.com")
print(page.title, page.markdown, page.links, page.images)
```

## Choose a tool

Add `-e name` to any command. Run `naom-scraper engines` to see which are ready.

| Name | Built on | Use it for | Install |
| --- | --- | --- | --- |
| `http` | httpx | Simple pages. Start here | Always there |
| `crawl4ai` | [Crawl4AI](https://github.com/unclecode/crawl4ai) | Pages built with JavaScript | `[crawl4ai]`, then `crawl4ai-setup` |
| `scrapling` | [Scrapling](https://github.com/D4Vinci/Scrapling) | Simple pages, another route | `[scrapling]` |
| `scrapy` | [Scrapy](https://github.com/scrapy/scrapy) | Simple pages, another route | `[scrapy]` |
| `crawlee` | [Crawlee](https://github.com/apify/crawlee) | Simple pages, another route | `[crawlee]` |
| `firecrawl` | [Firecrawl](https://github.com/firecrawl/firecrawl) | Your own Firecrawl server, or its cloud | `[firecrawl]`, then set `FIRECRAWL_API_URL` or `FIRECRAWL_API_KEY` |
| `--ask` | [ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai) | Data by asking in words | `[ai]`, then set `SCRAPER_AI_MODEL` |

To install with a tool, or with everything:

```bash
pip install "naom-scraper[crawl4ai] @ git+https://github.com/TechNaom/naom-scraper"
pip install "naom-scraper[all] @ git+https://github.com/TechNaom/naom-scraper"
```

If a page comes back empty, it is probably built with JavaScript. Try `-e crawl4ai`.

## How it behaves

- It gives its own name to websites and does not pretend to be a normal browser.
- It waits 1 second between requests to a site. Change with `--delay`.
- It follows robots.txt. Turn off with `--no-robots` for your own site, or when you have permission.
- When a site refuses or shows a human check, it stops and tells you.

It works the same on every website. What you scrape and how you use it is your decision and your responsibility, including the site's terms, copyright and privacy law.

## Licence

Our code is [MIT](LICENSE). Every project we build on keeps its own licence, listed in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

This product includes software developed by UncleCode (https://x.com/unclecode) as part of the Crawl4AI project (https://github.com/unclecode/crawl4ai).

## Working on it

```bash
pip install -e ".[all,dev]"
pytest
```

Tests use a small website on your own computer. To add a tool, copy a file in `naom_scraper/engines/`, give it a `get` function and add one line to `ENGINES` in `naom_scraper/core.py`.
