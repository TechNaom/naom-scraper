import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from naom_scraper import polite

SHOP = """<html><head><title> Test  Shop </title></head><body><nav>MENU</nav><main><h1>Boxes</h1>
<div class="item"><h2>Small box</h2><span class="price">₹40</span><a href="/small#x">See</a></div>
<div class="item"><h2>Big box</h2><span class="price">₹90</span><a href="/big">See</a></div>
<img src="/s.png" srcset="/s.png 1x, /big.png 2x"><img src="/private/x.png"><img src="/small"><a href="/private/a">p</a><a href="/missing">m</a><a href="https://example.com/x">out</a></main><footer>FOOT</footer></body></html>"""
JS = "<html><head><title>JS</title></head><body><main id=m>loading</main><script>document.getElementById('m').textContent='made by script'</script></body></html>"


class H(BaseHTTPRequestHandler):
    seen = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        H.seen.append((self.path, self.headers.get("User-Agent")))
        p = self.path
        if p == "/robots.txt":
            return self.out(200, "User-agent: *\nDisallow: /private\n", "text/plain")
        if p == "/old":
            self.send_response(302); self.send_header("Location", "/"); self.end_headers(); return
        pages = {"/": SHOP, "/js": JS, "/small": "<title>Small</title><p>small page</p>", "/big": "<title>Big</title><p>big page</p>",
                 "/check": "<title>Just a moment...</title>"}
        if p == "/big.png":
            return self.out(200, "PNGDATA", "image/png")
        if p == "/refuse":
            return self.out(403, "no")
        return self.out(200, pages[p]) if p in pages else self.out(404, "nothing")

    def out(self, code, body, kind="text/html; charset=utf-8"):
        b = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


@pytest.fixture
def site():
    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    H.seen.clear()
    polite.forget()
    yield f"http://127.0.0.1:{s.server_port}"
    s.shutdown()


@pytest.fixture
def fake_service():
    """Stands in for a Firecrawl server and an AI model, so tests need no account."""
    import json

    calls = []

    class F(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            calls.append((self.path, body))
            if self.path.endswith("/scrape"):
                out = {"success": True, "data": {"rawHtml": SHOP, "metadata": {"statusCode": 200, "url": body["url"]}}}
            else:
                out = {"id": "1", "object": "chat.completion", "created": 1, "model": "m", "choices": [{"index": 0, "finish_reason": "stop",
                       "message": {"role": "assistant", "content": '{"names": ["Small box", "Big box"]}'}}],
                       "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
            b = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

    s = ThreadingHTTPServer(("127.0.0.1", 0), F)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}", calls
    s.shutdown()
