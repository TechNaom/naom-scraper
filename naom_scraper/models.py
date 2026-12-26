from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Page:
    url: str
    html: str = ""
    status: int | None = None
    engine: str = ""
    title: str = ""
    markdown: str = ""
    links: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    data: Any = None

    def to_dict(self, html: bool = False) -> dict:
        d = asdict(self)
        if not html:
            d.pop("html")
        return d
