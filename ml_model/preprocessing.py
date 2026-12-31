"""Turn a web page into 5 numbers."""

import re
from urllib.parse import urljoin, urlsplit

import httpx

# Things that AI tools like to put on a page. The ideas come from
# https://github.com/JCarterJohnson/vibecoded-design-tells
SIGNS = {
    "long_dashes": "\u2014|&mdash;",
    "emojis": "[\U0001f300-\U0001faff\u2600-\u27bf]",
    "buzzwords": "(?i)elevate|seamless|effortless|unlock|empower|crafted|curated|tailored|journey",
    "glass_effects": "backdrop-filter|backdrop-blur",
    "spaced_labels": r"letter-spacing:\s*0?\.\d|tracking-wid",
}


def download_page(url: str) -> str:
    """Return the HTML of a page together with its own CSS files."""
    response = httpx.get(url, timeout=10, follow_redirects=True).raise_for_status()
    page = response.text
    for link in re.findall(r'<link[^>]+href="([^"]+\.css)', response.text):
        css_url = urljoin(str(response.url), link)
        same_site = urlsplit(css_url).netloc == urlsplit(str(response.url)).netloc
        # .min.css files are ready-made libraries, they say nothing about the author
        if same_site and ".min." not in css_url:
            css = httpx.get(css_url, timeout=10)
            if css.is_success:
                page += css.text
    return page


def count_signs(page: str) -> list[float]:
    """Count every sign per 10,000 characters, so long pages are not punished."""
    if not page.strip():
        raise ValueError("The page is empty")
    return [10_000 * len(re.findall(sign, page)) / len(page) for sign in SIGNS.values()]
