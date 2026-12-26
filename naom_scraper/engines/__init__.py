"""Each engine has get(url, user_agent, timeout) and returns (status, html, final_url)."""
from ..errors import EngineMissing


def missing(name: str) -> EngineMissing:
    return EngineMissing(f"'{name}' is not installed. Run: pip install 'naom-scraper[{name}] @ git+https://github.com/TechNaom/naom-scraper'")
