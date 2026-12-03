#!/usr/bin/env python3
"""Verify both locales, concept coverage, image assets, and upstream navigation."""

import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from assemble import COMICS, NUMBERED_STORIES, SPEAKERS, TOPICS, inline, lettering_data, opening_comics


ROOT = Path(__file__).resolve().parents[1]
PUBLISH = ROOT / 'docs'
SITE = json.loads((PUBLISH / 'upstream-revision.json').read_text())
BASE = SITE['base']
NUMBERS = [f'{i:03}' for i in range(1, 501)]


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, href in attrs:
            if name in ('href', 'src', 'srcset') and href:
                url = urlsplit(href)
                if not url.scheme and not url.netloc and url.path:
                    self.links.append(unquote(url.path))


def check_links(page):
    parser = LocalLinks()
    parser.feed(page.read_text())
    for href in parser.links:
        if href.startswith('/'):
            assert href.startswith(BASE + '/'), (page, href)
            target = PUBLISH / href.removeprefix(BASE).lstrip('/')
        else:
            target = page.parent / href
        if target.is_dir():
            target /= 'index.html'
        assert target.is_file(), (page, href)


def verify_menu(prefix, expected):
    gallery = PUBLISH / (prefix.lstrip('/') + '/concepts').lstrip('/')
    learn_root = BASE + prefix + '/concepts/'
    other_root = BASE + ('/concepts/' if prefix else '/en/concepts/')
    topics = sorted((gallery / 'topics').glob('*/index.html'))
    assert len(topics) == 25
    menu = (gallery / 'index.html').read_text()
    catalogue = TOPICS['en' if prefix else 'zh-CN']
    assert menu.count('class="catalog-cover"') == len(COMICS)
    for slug in COMICS:
        assert f'href="{slug}/" aria-labelledby="cover-{slug}"' in menu
        assert f'src="{BASE}/assets/concepts/panels/{slug}/2.webp"' in menu
    assert 'href="#topics"' in menu and 'id="topics"' in menu
    assert menu.count('class="directory-group"') == len(catalogue['groups'])
    for group, _, _, members in catalogue['groups']:
        assert f'id="tab-{group}" href="#{group}"' in menu
        section = menu.split(f'class="directory-group" id="{group}"', 1)[1].split('</section>', 1)[0]
        assert 'hidden' not in section.split('>', 1)[0]
        links = re.findall(r'href="topics/([^/]+)/"', section)
        assert links == [catalogue['chapters'][index - 1][0] for index in members]
        for slug in links:
            topic = (gallery / 'topics' / slug / 'index.html').read_text()
            assert f'href="../../#{group}"' in topic
    assert all(copy not in menu for copy in ('题库', '学习阶段', '只看已配图', 'Quiz bank'))
    assert f'class="language-link" href="{other_root}"' in menu
    help_root = BASE + prefix + '/help/'
    for section in ('/', '/help/', '/concepts/'):
        page = PUBLISH / (prefix + section).lstrip('/') / 'index.html'
        nav = page.read_text().split('<nav class="site-nav"', 1)[1].split('</nav>', 1)[0]
        assert nav.index(f'href="{help_root}"') < nav.index(f'href="{learn_root}"'), page
    listed = []
    for page in topics:
        name = page.parent.name
        assert f'href="topics/{name}/"' in menu, page
        content = page.read_text()
        assert f'class="language-link" href="{other_root}topics/{name}/"' in content, page
        subjects = re.findall(r'data-concept-id="(\d{3})"', content)
        assert len(subjects) <= 20, page
        listed.extend(subjects)
    assert sorted(listed) == expected
    chapter_paths = [f'topics/{slug}/' for slug, _, _ in catalogue['chapters']]
    story_paths = [*(f'{slug}/' for slug in COMICS), *(f'questions/{number}/' for number in expected)]
    for paths in (chapter_paths, story_paths):
        for index, path in enumerate(paths):
            html = (gallery / path / 'index.html').read_text()
            nav = html.split('<nav class="reader-turn"', 1)[1].split('</nav>', 1)[0]
            next_link = re.search(r'<a class="reader-next" href="([^"]+)"([^>]*)><div><span>[^<]+</span><strong>(.*?)</strong>', nav)
            assert next_link, path
            if index + 1 < len(paths):
                following = paths[index + 1]
                assert next_link[1] == learn_root + following and 'rel="next"' in next_link[2], path
                target = (gallery / following / 'index.html').read_text()
                assert re.search(r'<h1>(.*?)</h1>', target)[1] == next_link[3], path
            else:
                assert next_link[1] == learn_root + '#topics' and 'rel="next"' not in nav, path
            previous = re.findall(r'<a class="reader-prev" href="([^"]+)" rel="prev">', nav)
            assert previous == ([learn_root + paths[index - 1]] if index else []), path
    return gallery


def verify_art(gallery, prefix, expected):
    art = PUBLISH / 'assets/concepts' / prefix.lstrip('/') / 'questions'
    images = sorted(art.glob('*.webp'))
    actual = [image.stem for image in images]
    manifest = json.loads((gallery / 'images.json').read_text())
    assert manifest == {'total': 500, 'illustrated': len(actual), 'images': actual}
    assert set(actual) <= set(expected)
    digests = set()
    for file in images:
        image = file.read_bytes()
        assert image[:4] == b'RIFF' and image[8:12] == b'WEBP' and len(image) > 10_000, file
        digests.add(hashlib.sha256(image).hexdigest())
    assert len(digests) == len(images)
    boarded = set()
    for number in NUMBERS:
        page = gallery / f'questions/{number}/index.html'
        content = page.read_text()
        assert 'class="concept-art"' not in content and f'questions/{number}.webp' not in content, page
        if 'class="concept-panels"' in content:
            assert number in NUMBERED_STORIES and number in expected
            edition = NUMBERED_STORIES[number]
            lead = edition['answer'][bool(prefix)] if 'answer' in edition else None
            verify_episode(number, content, len(edition['panels']), lead)
            for signal, meaning in edition.get('signals', []):
                assert f'<dt>{inline(signal)}</dt><dd>{inline(meaning[bool(prefix)])}</dd>' in content, page
            screen_count = sum(len(panel.get('screen', [])) for panel in edition['panels'])
            assert content.count('class="concept-monitor"') == screen_count, page
            boarded.add(number)
        else:
            assert 'class="concept-answer"' in content, page
        if prefix:
            assert ('content="noindex"' not in content) == (number in expected), page
    for episode, _, _, _, _, lead, _ in opening_comics('en' if prefix else 'zh-CN'):
        page = gallery / episode / 'index.html'
        comic = page.read_text()
        verify_episode(episode, comic, 3, lead)
        assert '阅读完整文字' not in comic and '<details' not in comic, page
        other = '' if prefix else '/en'
        assert f'class="language-link" href="{BASE}{other}/concepts/{episode}/"' in comic, page
    for page in gallery.rglob('*.html'):
        check_links(page)
    return actual, boarded


def verify_episode(slug, content, panel_count, lead):
    assert f'data-panels="{panel_count}"' in content and content.count('class="concept-panel"') == panel_count, slug
    assert 'class="concept-panel__balloon"' in content and '<details' not in content, slug
    assert 'class="concept-answer"' not in content, slug
    assert f'src="{BASE}/js/comic-lettering.js"' in content and '娘' not in content, slug
    if lead:
        answer = f'<p class="concept-lead">{inline(lead)}</p>'
        assert content.count(answer) == 1, slug
        assert content.index('</h1>') < content.index(answer) < content.index('<ol class="concept-panels"'), slug
    frames = content.split('<figure class="concept-panel">')[1:]
    for frame, layout in zip(frames, lettering_data()['panels'][slug], strict=True):
        scene, rest = frame.split('<div class="concept-panel__dialogue">', 1)
        speech = rest.split('</figure>', 1)[0].split('<figcaption', 1)[0]
        assert 'class="concept-panel__ink"' in scene and '<img ' in scene, slug
        assert '<b>' not in speech and '<strong>' not in speech, slug
        voices = [int(n) for n in re.findall(r'class="concept-panel__balloon" data-face="(-?\d+)"', speech)]
        assert voices == layout['voices'] and speech.count('class="sr-only"') == len(voices), slug
        assert speech.count('class="concept-panel__portrait"') == voices.count(-1), slug
        assert all(n == -1 or 0 <= n < len(layout['faces']) for n in voices), slug
        assert all(0 <= l < r <= 100 and 0 <= t < b <= 100 for l,t,r,b in layout['faces'] + layout.get('keep', [])), slug
        assert re.fullmatch(r'[0-9]{24}', layout['detail']), slug
    for index in range(1, panel_count + 1):
        path = f'assets/concepts/panels/{slug}/{index}.webp'
        assert content.count(f'<img src="{BASE}/{path}"') == 1, path
        panel = (PUBLISH / path).read_bytes()
        assert panel[:4] == b'RIFF' and panel[8:12] == b'WEBP' and len(panel) > 5000, path


def verify(require_all, all_comics):
    assert not (PUBLISH / 'CNAME').exists()
    assert (PUBLISH / 'index.html').is_file() and (PUBLISH / '.nojekyll').is_file()
    for name, folder in (('comic-lettering.js', 'js'), ('concept-library.css', 'css'),
                         ('concept-index.css', 'css'), ('concept-index.js', 'js')):
        assert (PUBLISH / folder / name).read_bytes() == (ROOT / 'site' / name).read_bytes(), name
    portraits = lettering_data()['portraits']
    assert portraits.keys() == SPEAKERS.keys()
    for source, size, x, y in portraits.values():
        assert (PUBLISH / 'assets/concepts/panels' / (source + '.webp')).is_file()
        assert size >= 100 and 0 <= x <= 100 and 0 <= y <= 100
    translations = sorted(number for file in (ROOT / 'data/english').glob('*.json') for number in json.loads(file.read_text()))
    assert len(translations) == len(set(translations)) and set(translations) <= set(NUMBERS)
    zh = verify_menu('', NUMBERS)
    en = verify_menu('/en', translations)
    for gallery in (zh, en):
        assert len(list((gallery / 'questions').glob('*/index.html'))) == 500
    (original, zh_comics), (localized, en_comics) = verify_art(zh, '', NUMBERS), verify_art(en, '/en', translations)
    assert set(localized) <= set(original)
    assert zh_comics == en_comics
    art = PUBLISH / 'assets/concepts/panels'
    assert {folder.name for folder in art.iterdir() if folder.name not in COMICS} == zh_comics
    if require_all:
        assert translations == NUMBERS, f'{len(translations)} of 500 concepts translated'
        assert original == localized == NUMBERS, f'{len(original)} originals, {len(localized)} English versions of 500 images'
    if all_comics:
        assert set(NUMBERED_STORIES) == set(NUMBERS), f'{len(NUMBERED_STORIES)} of 500 comic scripts are ready'
        assert zh_comics == set(NUMBERS), f'{len(zh_comics)} of 500 concepts have completed comics'
    print(f'Verified 500 Chinese concepts, {len(translations)} English texts, {len(zh_comics)} numbered bilingual comics and 2 opening comics')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--complete', action='store_true', help='Require all 500 localized texts and illustrations')
    parser.add_argument('--all-comics', action='store_true', help='Require a completed panel story for every numbered concept')
    args = parser.parse_args()
    verify(args.complete, args.all_comics)
