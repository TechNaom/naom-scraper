import csv
import json
import time

import pytest
from conftest import H

from naom_scraper import Blocked, EngineMissing, NotAllowed, ScrapeError, crawl, engines, polite, save_images, scrape
from naom_scraper.cli import main


def test_page(site):
    p = scrape(site + "/", delay=0)
    assert p.title == "Test Shop" and p.status == 200
    assert "# Boxes" in p.markdown and "MENU" not in p.markdown and "FOOT" not in p.markdown
    assert site + "/small" in p.links


def test_title_is_not_mixed_into_text(site):
    assert scrape(site + "/small", delay=0).markdown == "small page"


def test_fields(site):
    p = scrape(site + "/", fields={"name": "h2", "price": ".price", "link": "a@href", "none": ".nope"}, each=".item", delay=0)
    assert p.data == [{"name": "Small box", "price": "₹40", "link": "/small#x", "none": None},
                      {"name": "Big box", "price": "₹90", "link": "/big", "none": None}]


def test_robots_is_followed(site):
    with pytest.raises(NotAllowed):
        scrape(site + "/private/a", delay=0)
    assert all(path != "/private/a" for path, _ in H.seen)


def test_robots_can_be_turned_off(site):
    with pytest.raises(ScrapeError, match="404"):
        scrape(site + "/private/a", delay=0, robots=False)
    assert "/robots.txt" not in [path for path, _ in H.seen]


def test_robots_unreachable_means_no():
    polite.forget()
    with pytest.raises(NotAllowed):
        scrape("http://127.0.0.1:9/", delay=0)


@pytest.mark.parametrize("path", ["/refuse", "/check"])
def test_stops_when_refused(site, path):
    with pytest.raises(Blocked):
        scrape(site + path, delay=0)


def test_bad_input(site):
    for u in ("file:///etc/passwd", "hello"):
        with pytest.raises(ScrapeError):
            scrape(u)
    with pytest.raises(ScrapeError):
        scrape(site, engine="nope")
    with pytest.raises(ScrapeError):
        scrape(site + "/missing", delay=0)


def test_crawl_stays_and_skips(site):
    skipped = []
    pages = list(crawl(site + "/", delay=0, on_skip=lambda u, e: skipped.append(u)))
    assert [p.url for p in pages] == [site + "/", site + "/small", site + "/big"]
    assert sorted(skipped) == [site + "/missing", site + "/private/a"]
    assert len(list(crawl(site + "/", max_pages=2, delay=0))) == 2


def test_images(site, tmp_path):
    p, skipped = scrape(site + "/", delay=0), []
    assert p.images == [site + "/big.png", site + "/private/x.png", site + "/small"]
    saved = save_images(p, tmp_path, delay=0, on_skip=lambda u, e: skipped.append(u))
    assert [f.read_bytes() for f in saved] == [b"PNGDATA"] and saved[0].parent == tmp_path
    assert skipped == [site + "/private/x.png", site + "/small"]


def test_goes_slowly(site):
    t = time.monotonic()
    list(crawl(site + "/", max_pages=3, delay=0.3))
    assert time.monotonic() - t >= 0.6


def test_firecrawl_needs_setup(site, monkeypatch):
    monkeypatch.delenv("FIRECRAWL_API_URL", raising=False)
    monkeypatch.delenv("FIRECRAWL_API_KEY", raising=False)
    with pytest.raises(EngineMissing):
        scrape(site + "/", engine="firecrawl", delay=0)


def test_ai_needs_setup(site, monkeypatch):
    monkeypatch.delenv("SCRAPER_AI_MODEL", raising=False)
    with pytest.raises(EngineMissing):
        scrape(site + "/", ask="names", delay=0)


@pytest.mark.parametrize("engine", ["scrapling", "scrapy", "crawlee", "crawl4ai"])
def test_tool(site, engine):
    if not engines()[engine]["installed"]:
        pytest.skip("not installed")
    # Scrapling itself refuses to be redirected to a local address, so it starts at the page
    p = scrape(site + ("/" if engine == "scrapling" else "/old"), engine=engine, delay=0)
    assert p.title == "Test Shop" and "# Boxes" in p.markdown and p.url.rstrip("/") == site
    assert "₹40" in p.markdown
    assert {ua for path, ua in H.seen if path in ("/", "/old")} == {polite.USER_AGENT}, "must say who we are"
    with pytest.raises(Blocked):
        scrape(site + "/refuse", engine=engine, delay=0)


def test_javascript_page(site):
    if not engines()["crawl4ai"]["installed"]:
        pytest.skip("not installed")
    assert scrape(site + "/js", engine="crawl4ai", delay=0).markdown == "made by script"


def test_command_line(site, tmp_path, capsys):
    f = tmp_path / "out.csv"
    assert main(["get", site + "/", "--each", ".item", "--field", "name=h2", "--field", "price=.price", "-f", "csv", "-o", str(f)]) == 0
    assert [r["price"] for r in csv.DictReader(f.open(encoding="utf-8-sig"))] == ["₹40", "₹90"]
    assert f.read_bytes().startswith(b"\xef\xbb\xbf"), "Excel needs this mark"
    j = tmp_path / "out.json"
    assert main(["crawl", site + "/", "--delay", "0", "-f", "json", "-o", str(j)]) == 0
    assert len(json.loads(j.read_text(encoding="utf-8"))) == 3
    assert main(["get", site + "/refuse", "--delay", "0"]) == 1
    assert "Stopped" in capsys.readouterr().err
    assert main(["engines"]) == 0


def test_firecrawl_call(site, fake_service, monkeypatch):
    if not engines()["firecrawl"]["installed"]:
        pytest.skip("not installed")
    server, calls = fake_service
    monkeypatch.setenv("FIRECRAWL_API_URL", server)
    p = scrape(site + "/", engine="firecrawl", delay=0)
    assert p.title == "Test Shop" and p.status == 200
    assert calls[0][1]["headers"]["User-Agent"] == polite.USER_AGENT


def test_ai_call(site, fake_service, monkeypatch):
    pytest.importorskip("scrapegraphai")
    import tiktoken  # counts words for the model. The real one downloads a file, so use a stand-in

    class Enc:
        def encode(self, text, **kw):
            return text.split()

    for name in ("get_encoding", "encoding_for_model"):
        monkeypatch.setattr(tiktoken, name, lambda *a, **k: Enc())
    server, calls = fake_service
    monkeypatch.setenv("SCRAPER_AI_MODEL", "openai/gpt-4o-mini")
    monkeypatch.setenv("SCRAPER_AI_KEY", "test")
    monkeypatch.setenv("SCRAPER_AI_URL", server + "/v1")
    assert scrape(site + "/", ask="List the box names", delay=0).data == {"names": ["Small box", "Big box"]}
    assert "Small box" in str(calls)
