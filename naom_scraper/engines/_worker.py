"""Runs a tool in its own process, because Scrapy and browsers want to own the event loop."""
import json
import os
import subprocess
import sys
import tempfile

from ..errors import ScrapeError


def run(module, url, user_agent, timeout):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        p = subprocess.run([sys.executable, "-m", f"naom_scraper.engines.{module}", url, user_agent, str(timeout), path],
                           capture_output=True, text=True, timeout=timeout + 60)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        if not raw:
            last = (p.stderr or p.stdout).strip().splitlines()[-1:] or ["no result"]
            raise ScrapeError(f"{module} could not open {url}: {last[0][:300]}")
        d = json.loads(raw)
        if d.get("error"):
            raise ScrapeError(f"{module} could not open {url}: {d['error'][:300]}")
        return d["status"], d["html"], d["url"]
    except subprocess.TimeoutExpired as e:
        raise ScrapeError(f"{module} took too long on {url}") from e
    finally:
        os.unlink(path)


def save(path, **d):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f)
