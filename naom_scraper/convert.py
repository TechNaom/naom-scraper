from __future__ import annotations

from urllib.parse import urldefrag, urljoin

from lxml import html as lhtml
from markdownify import markdownify

DROP = "//head|//title|//script|//style|//noscript|//template|//svg|//iframe"


def _tree(html: str):
    return lhtml.fromstring(html if html.strip() else "<html></html>")


def title(html: str) -> str:
    t = _tree(html).findtext(".//title")
    return " ".join(t.split()) if t else ""


def links(html: str, base: str) -> list[str]:
    out: dict[str, None] = {}
    for a in _tree(html).xpath("//a[@href]"):
        try:
            u = urldefrag(urljoin(base, a.get("href").strip()))[0]
        except ValueError:
            continue
        if u.startswith(("http://", "https://")):
            out[u] = None
    return list(out)


def images(html: str, base: str) -> list[str]:
    """Picture addresses on the page. Takes the largest size when a page offers several."""
    out: dict[str, None] = {}
    for el in _tree(html).xpath("//img|//meta[@property='og:image']"):
        best = el.get("src") or el.get("data-src") or el.get("content") or ""
        sizes = []
        for part in (el.get("srcset") or el.get("data-srcset") or "").split(", "):
            bits = part.strip().rsplit(" ", 1)
            if len(bits) == 2 and bits[1][:-1].replace(".", "", 1).isdigit():
                sizes.append((float(bits[1][:-1]), bits[0]))
        if sizes:
            best = max(sizes)[1]
        try:
            u = urljoin(base, best.strip()) if best.strip() else ""
        except ValueError:
            continue
        if u.startswith(("http://", "https://")):
            out[u] = None
    return list(out)


def to_markdown(html: str) -> str:
    """The main text of the page as Markdown, without menus, headers and footers when we can tell."""
    tree = _tree(html)
    for el in tree.xpath(DROP):
        el.drop_tree()
    main = tree.xpath("//main|//article|//*[@role='main']")
    if len(main) >= 1:
        root = main[0]
    else:
        root = tree
        for el in tree.xpath("//nav|//header|//footer|//aside"):
            el.drop_tree()
    text = markdownify(lhtml.tostring(root, encoding="unicode", with_tail=False), heading_style="ATX")
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(l for i, l in enumerate(lines) if l or (i and lines[i - 1])).strip()


def pick(html: str, fields: dict[str, str], each: str | None = None):
    """Take values out with CSS selectors.

    "h2.name" gives the text. "a.buy@href" gives an attribute.
    With `each`, one record is made for every matching block.
    """
    tree = _tree(html)

    def one(node):
        rec = {}
        for name, rule in fields.items():
            css, _, attr = rule.partition("@")
            found = node.cssselect(css) if css else [node]
            if not found:
                rec[name] = None
            else:
                v = found[0].get(attr) if attr else found[0].text_content()
                rec[name] = " ".join(v.split()) if v is not None else None
        return rec

    return [one(n) for n in tree.cssselect(each)] if each else one(tree)
