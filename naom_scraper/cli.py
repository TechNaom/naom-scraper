from __future__ import annotations

import argparse
import csv
import json
import sys

from . import ScrapeError, crawl, engines, save_images, scrape


def _write(pages, fmt, out):
    if fmt == "md":
        out.write("\n\n---\n\n".join(f"<!-- {p.url} -->\n\n{p.markdown}" for p in pages) + "\n")
    elif fmt == "html":
        out.write("\n".join(p.html for p in pages))
    elif fmt == "csv":
        rows = []
        for p in pages:
            for r in p.data if isinstance(p.data, list) else [p.data]:
                if isinstance(r, dict):
                    rows.append({"url": p.url, **r})
        if not rows:
            raise ScrapeError("CSV needs --field, and nothing matched.")
        w = csv.DictWriter(out, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
    else:
        json.dump([p.to_dict() for p in pages], out, ensure_ascii=False, indent=2)
        out.write("\n")


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows screens often cannot show signs such as ₹ without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="naom-scraper", description="Get web pages as clean text, data or pictures.",
                                 epilog="Includes software developed by UncleCode as part of the Crawl4AI project "
                                        "(https://github.com/unclecode/crawl4ai). All licences: THIRD_PARTY_LICENSES.md")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, about in (("get", "Get one page"), ("crawl", "Get many pages from one site")):
        p = sub.add_parser(name, help=about)
        p.add_argument("url")
        p.add_argument("-e", "--engine", default="http", choices=list(engines()))
        p.add_argument("-f", "--format", default="md", choices=["md", "json", "csv", "html"])
        p.add_argument("-o", "--output", help="Save to this file")
        p.add_argument("--field", action="append", default=[], metavar="NAME=CSS", help="Pick a value. Use CSS@attr for an attribute")
        p.add_argument("--each", metavar="CSS", help="The block that repeats, to get a list")
        p.add_argument("--delay", type=float, default=1.0, help="Seconds between requests (default 1)")
        p.add_argument("--images", metavar="FOLDER", help="Also save the pictures of each page here")
        p.add_argument("--no-robots", action="store_true", help="Do not check robots.txt. For your own site or with permission")
        if name == "get":
            p.add_argument("--ask", help="Say what you want in words. Needs an AI model")
        else:
            p.add_argument("--max-pages", type=int, default=20)
    sub.add_parser("engines", help="Show which tools are ready")
    a = ap.parse_args(argv)

    if a.cmd == "engines":
        for n, i in engines().items():
            print(f"{n:10} {'ready' if i['installed'] else 'not installed':14} {i['good_for']}")
        return 0
    fields = {}
    for f in a.field:
        k, eq, v = f.partition("=")
        if not eq or not k or not v:
            ap.error(f"--field needs NAME=CSS, got: {f}")
        fields[k] = v
    if a.each and not fields:
        ap.error("--each needs at least one --field")
    opts = dict(engine=a.engine, fields=fields or None, each=a.each, delay=a.delay, robots=not a.no_robots)
    pages, code = [], 0
    skip = lambda u, e: print(f"Skipped: {e}", file=sys.stderr)
    try:
        if a.cmd == "get":
            pages = [scrape(a.url, ask=a.ask, **opts)]
        else:
            for page in crawl(a.url, a.max_pages, on_skip=skip, **opts):
                pages.append(page)
                print(f"[{len(pages)}] {page.url}", file=sys.stderr)
    except ScrapeError as e:
        print(f"Stopped: {e}", file=sys.stderr)
        code = 1  # what we already have is still written below
    if a.images:
        n = sum(len(save_images(p, a.images, a.delay, not a.no_robots, on_skip=skip)) for p in pages)
        print(f"Saved {n} picture(s) to {a.images}", file=sys.stderr)
    if pages:
        try:
            if a.output:
                # Excel needs the "-sig" mark to read ₹ and other special characters correctly
                enc = "utf-8-sig" if a.format == "csv" else "utf-8"
                with open(a.output, "w", encoding=enc, newline="") as out:
                    _write(pages, a.format, out)
                print(f"Saved {len(pages)} page(s) to {a.output}", file=sys.stderr)
            else:
                _write(pages, a.format, sys.stdout)
        except ScrapeError as e:
            print(f"Stopped: {e}", file=sys.stderr)
            code = 1
    return code


if __name__ == "__main__":
    raise SystemExit(main())
