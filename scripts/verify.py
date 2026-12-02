#!/usr/bin/env python3
"""Verify question pages, image inventory, and the deployed site layout."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit


PUBLISH = Path(__file__).resolve().parents[1] / "docs"
SITE = json.loads((PUBLISH / "upstream-revision.json").read_text())
BASE = SITE["base"]
NUMBERS = [f"{i:03}" for i in range(1, 501)]


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, href in attrs:
            if name in ("href", "src", "srcset") and href:
                url = urlsplit(href)
                if not url.scheme and not url.netloc and url.path:
                    self.links.append(unquote(url.path))


def check_links(page):
    parser = LocalLinks()
    parser.feed(page.read_text())
    for href in parser.links:
        if href.startswith("/"):
            assert href.startswith(BASE + "/"), (page, href)
            target = PUBLISH / href.removeprefix(BASE).lstrip("/")
        else:
            target = page.parent / href
        if target.is_dir():
            target /= "index.html"
        assert target.is_file(), (page, href)


def verify(require_all):
    assert not (PUBLISH / "CNAME").exists()
    assert (PUBLISH / "index.html").is_file() and (PUBLISH / ".nojekyll").is_file()
    gallery = PUBLISH / "concepts"
    asset = PUBLISH / "assets/concepts/questions"
    manifest = json.loads((gallery / "images.json").read_text())
    image_paths = sorted(asset.glob("*.webp"))
    actual = [path.stem for path in image_paths]
    assert manifest == {"total": 500, "illustrated": len(actual), "images": actual}
    assert set(actual) <= set(NUMBERS)
    assert not require_all or actual == NUMBERS, f"{len(actual)} of 500 images present"
    assert len(list((gallery / "questions").glob("*/index.html"))) == 500
    topics = sorted((gallery / "topics").glob("*/index.html"))
    assert len(topics) == 25
    menu = (gallery / "index.html").read_text()
    assert menu.count('class="concept-settings-section"') == 5
    assert all(copy not in menu for copy in ('题库', '学习阶段', '只看已配图'))
    listed = []
    for page in topics:
        assert f'href="topics/{page.parent.name}/"' in menu, page
        subjects = re.findall(r'data-concept-id="(\d{3})"', page.read_text())
        assert len(subjects) == 20, page
        listed.extend(subjects)
    assert sorted(listed) == NUMBERS
    digests = set()
    for file in image_paths:
        image = file.read_bytes()
        assert image[:4] == b"RIFF" and image[8:12] == b"WEBP" and len(image) > 10_000, file
        digests.add(hashlib.sha256(image).hexdigest())
    assert len(digests) == len(image_paths)
    for number in NUMBERS:
        page = gallery / f"questions/{number}/index.html"
        content = page.read_text()
        assert ('class="concept-art"' in content) == (number in actual), page
    for page in gallery.rglob("*.html"):
        check_links(page)
    for episode in ("q-why-sandbox", "q-e2b-sandbox"):
        comic = (gallery / episode / "index.html").read_text()
        assert 'class="concept-art"' in comic and 'aria-describedby="comic-dialogue"' in comic, episode
        assert "阅读完整文字" not in comic and "<details" not in comic, episode
    for page in (PUBLISH / "index.html", PUBLISH / "en/index.html", PUBLISH / "help/index.html", gallery / "index.html"):
        nav = page.read_text().split('<nav class="site-nav"', 1)[1].split('</nav>', 1)[0]
        help_root = f'{BASE}/en/help/' if page.relative_to(PUBLISH).parts[0] == 'en' else f'{BASE}/help/'
        assert nav.index(f'href="{help_root}"') < nav.index(f'href="{BASE}/concepts/"'), page
    print(f"Verified 500 question pages and {len(actual)} illustrated answers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--complete", action="store_true", help="Require all 500 images")
    verify(parser.parse_args().complete)
