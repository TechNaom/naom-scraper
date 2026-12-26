"""Save the pictures of a page."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import httpx

from . import polite
from .errors import NotAllowed, ScrapeError

KINDS = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/gif": ".gif",
         "image/avif": ".avif", "image/svg+xml": ".svg"}
LIMIT = 25 * 1024 * 1024


def _name(url: str, kind: str) -> str:
    parts = urlsplit(url)
    path = parse_qs(parts.query).get("url", [parts.path])[0]  # some sites wrap the real address
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(unquote(path)).stem).strip(".-")[:60] or "image"
    return f"{stem}-{hashlib.sha256(url.encode()).hexdigest()[:6]}{KINDS[kind]}"


def save_images(page, folder, delay: float = 1.0, robots: bool = True, timeout: float = 30.0, on_skip=None) -> list[Path]:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    saved = []
    for url in page.images:
        try:
            if robots:
                polite.check_robots(url)
            polite.wait_turn(url, delay)
            data = b""
            with httpx.stream("GET", url, headers={"User-Agent": polite.USER_AGENT}, timeout=timeout,
                              follow_redirects=True) as r:
                kind = r.headers.get("content-type", "").split(";")[0].strip().lower()
                if r.status_code != 200 or kind not in KINDS:
                    raise ScrapeError(f"{url} is not a picture we can save ({r.status_code}, {kind or 'no type'})")
                for chunk in r.iter_bytes():
                    data += chunk
                    if len(data) > LIMIT:
                        raise ScrapeError(f"{url} is larger than 25 MB")
        except (NotAllowed, ScrapeError, httpx.HTTPError) as e:
            if on_skip:
                on_skip(url, e)
            continue
        path = folder / _name(url, kind)
        path.write_bytes(data)
        saved.append(path)
    return saved
