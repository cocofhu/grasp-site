#!/usr/bin/env python3
"""Assemble the upstream Grasp site and the bilingual concepts pages."""

import argparse
import json
import re
import shutil
from functools import lru_cache
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLISH = ROOT / 'docs'
DATA = ROOT / 'data'
QUESTIONS = json.loads((DATA / 'questions.json').read_text())['questions']
TOPICS = {
    'zh-CN': json.loads((DATA / 'topics.json').read_text()),
    'en': json.loads((DATA / 'topics-en.json').read_text()),
}
NUMBERS = [f'{i:03}' for i in range(1, 501)]
COMICS = ['q-why-sandbox', 'q-e2b-sandbox']
LABELS = {
    'zh-CN': {
        'title': '概念图解',
        'description': '按主题查看 Grasp 的工作方式、运行环境和部署说明。',
        'summaries': ['两次运行各用一份代码。误删文件时，另一份副本仍可打开。', 'AI 在一台隔离的 Linux 微虚拟机里运行。你用自己的浏览器打开预览。'],
        'jump': '跳到正文', 'home': 'Grasp 主页', 'quick': '快速上手', 'grasp': 'Grasp 源码',
        'source': '本站源码', 'credits': '角色与图源', 'related': '相关链接', 'breadcrumb': '页面位置',
        'location': '沙箱漫画', 'original': '打开漫画原图', 'comic': '三格漫画',
        'sequence': '相邻概念', 'prev': '上一个概念', 'next': '下一个概念', 'copy': '复制', 'copied': '已复制',
        'copy_error': '无法访问剪贴板，请手动选择并复制。',
    },
    'en': {
        'title': 'Concept Comics',
        'description': 'Explore Grasp by topic, from running a task to deployment and operations.',
        'summaries': ['Each run has its own copy of the code. If you delete a file in one run, the other copy stays intact.', 'The agent runs in an isolated Linux microVM. You open the preview in your own browser.'],
        'jump': 'Skip to content', 'home': 'Grasp home', 'quick': 'Quickstart', 'grasp': 'Grasp source',
        'source': 'Site source', 'credits': 'Characters and sources', 'related': 'Related links', 'breadcrumb': 'Page location',
        'location': 'Sandbox comics', 'original': 'Open full-size comic', 'comic': 'Three-panel comic',
        'sequence': 'Adjacent concepts', 'prev': 'Previous concept', 'next': 'Next concept', 'copy': 'Copy', 'copied': 'Copied',
        'copy_error': 'Clipboard unavailable. Select and copy the text manually.',
    },
}


def translations():
    records = {}
    for file in sorted((DATA / 'english').glob('*.json')):
        group = json.loads(file.read_text())
        assert not (records.keys() & group.keys()), file
        records.update(group)
    assert set(records) <= set(NUMBERS)
    assert all(len(pair) == 2 and all(pair) for pair in records.values())
    return records


ENGLISH = translations()


def prefixed(lang, route):
    return '/en' + route if lang == 'en' else route


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def copy_asset(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def inline(text):
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', escape(text))


def comic_text(lang):
    name = 'opening-comics-en.md' if lang == 'en' else 'opening-comics.md'
    copy = (DATA / name).read_text()
    sections = re.split(r'^## (.+)\n', copy, flags=re.M)[3:]
    assert len(sections) == 4, name
    for i, slug in enumerate(COMICS):
        title, body = sections[i * 2:i * 2 + 2]
        parts = re.findall(r'^\*\*(.+)\*\*\n\n([^\n]+)', body, flags=re.M)
        assert len(parts) == 5, title
        dialogue = ' '.join(text for _, text in parts[1:4])
        yield slug, title, LABELS[lang]['summaries'][i], dialogue


@lru_cache(maxsize=2)
def chrome(base, lang):
    homepage = (PUBLISH / prefixed(lang, '/index.html').lstrip('/')).read_text()
    header = re.search(r'<header class="site-header">[\s\S]*?</header>', homepage)[0]
    header = header.replace('href="#deploy"', f'href="{base}{prefixed(lang, "/")}#deploy"')
    concept = f'href="{base}{prefixed(lang, "/concepts/")}"'
    header = header.replace(concept, f'{concept} aria-current="page"')
    search = re.search(r'<dialog class="search-dialog"[\s\S]*?</dialog>', homepage)[0]
    return header, search


def html_page(base, site_url, lang, route, title, description, content, translated=True):
    labels = LABELS[lang]
    locale_base = base + prefixed(lang, '')
    opposite = 'zh-CN' if lang == 'en' else 'en'
    header, search = chrome(base, lang)
    counterpart = base + prefixed(opposite, route)
    header = re.sub(r'(<a class="language-link" href=")[^"]+(")', rf'\g<1>{counterpart}\g<2>', header, count=1)
    zh_url = site_url + route
    en_url = site_url + prefixed('en', route)
    language_tags = f'<link rel="alternate" hreflang="zh-CN" href="{zh_url}">'
    if translated:
        language_tags += f'\n  <link rel="alternate" hreflang="en" href="{en_url}">'
    robots = '<meta name="robots" content="noindex">\n  ' if lang == 'en' and not translated else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#ffffff">
  <title>{escape(title)} · Grasp</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{site_url}{prefixed(lang, route)}">
  {language_tags}
  {robots}<link rel="icon" href="{base}/assets/logo-mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{base}/css/tokens.css">
  <link rel="stylesheet" href="{base}/css/site.css">
  <link rel="stylesheet" href="{base}/css/concept-library.css">
  <noscript><style>[data-search-open] {{ display: none; }}</style></noscript>
  <script src="{base}/js/locale.js" defer></script>
  <script src="{base}/js/docs.js" defer></script>
</head>
<body class="concept-page" data-copy="{labels['copy']}" data-copied="{labels['copied']}" data-copy-error="{labels['copy_error']}">
  <a class="skip-link" href="#main">{labels['jump']}</a>
  {header}
  {content}
  <footer class="concept-footer"><div class="concept-shell">
    <nav aria-label="{labels['related']}">
      <a href="{locale_base}/">{labels['home']}</a><a href="{locale_base}/guide/quick-start/">{labels['quick']}</a>
      <a href="https://github.com/cocofhu/grasp">{labels['grasp']}</a><a href="https://github.com/cocofhu/grasp-site">{labels['source']}</a>
      <a href="{locale_base}/concepts/credits/">{labels['credits']}</a>
    </nav>
  </div></footer>
  {search}
</body>
</html>
'''


def thumbnail(base, number):
    return f'<img src="{base}/assets/concepts/thumbs/{number}.webp" alt="" width="280" height="170" loading="lazy" decoding="async">'


def settings_heading(title, description):
    return f'''<div class="concept-settings-heading"><span class="concept-emblem" aria-hidden="true"><i></i></span>
      <div><h1>{escape(title)}</h1><p>{escape(description)}</p></div></div>'''


def settings_row(href, title, description='', art='', number=None):
    text = f'<p>{escape(description)}</p>' if description else ''
    mark = f' data-concept-id="{number}"' if number else ''
    return f'''<li class="concept-settings-row"{mark}>
      <a href="{href}"><div class="concept-settings-copy"><strong>{inline(title)}</strong>{text}</div>{art}</a>
    </li>'''


def breadcrumb(lang, href='../../', tail=''):
    names = LABELS[lang]
    trailing = '<span aria-hidden="true"> / </span>' + tail if tail else ''
    return f'<nav class="concept-breadcrumb" aria-label="{names["breadcrumb"]}"><a href="{href}">{names["title"]}</a>{trailing}</nav>'


def catalog(base, site_url, lang):
    labels = LABELS[lang]
    title, description = labels['title'], labels['description']
    comics = [settings_row(f'{slug}/', name, summary, f'<img src="{base}/assets/concepts/{slug}-panels.webp" alt="" width="1110" height="370" decoding="async">')
              for slug, name, summary, _ in comic_text(lang)]
    sections = []
    for slug, group, summary, members in TOPICS[lang]['groups']:
        rows = list(comics) if slug == 'environment' else []
        for chapter in members:
            topic, name, detail = TOPICS[lang]['chapters'][chapter - 1]
            rows.append(settings_row(f'topics/{topic}/', name, detail))
        sections.append(f'''<section class="concept-settings-section" id="{slug}" aria-labelledby="title-{slug}">
          <header><h2 id="title-{slug}">{escape(group)}</h2><p>{escape(summary)}</p></header>
          <ul class="concept-settings-rows">{''.join(rows)}</ul>
        </section>''')
    content = f'''<main id="main" class="concept-shell concept-settings">
      {settings_heading(title, description)}
      {''.join(sections)}
    </main>'''
    return html_page(base, site_url, lang, '/concepts/', title, description, content)


def topic_page(base, site_url, lang, chapter, items, ready):
    slug, title, description = chapter
    rows = []
    for item in items:
        number = item['id']
        if lang == 'en' and number not in ENGLISH:
            continue
        item_title = ENGLISH[number][0] if lang == 'en' else item['question']
        art = thumbnail(base, number) if number in ready else ''
        rows.append(settings_row(f'../../questions/{number}/', item_title, art=art, number=number))
    content_list = f'<ul class="concept-settings-section concept-settings-rows" aria-label="{escape(title)}">{"".join(rows)}</ul>' if rows else ''
    fallback = f'<p><a href="{base}/concepts/topics/{slug}/" hreflang="zh-CN">Read the full topic in Chinese</a></p>' if len(rows) < len(items) else ''
    content = f'''<main id="main" class="concept-shell concept-settings">
      {breadcrumb(lang)}
      {settings_heading(title, description)}
      {content_list}{fallback}
    </main>'''
    return html_page(base, site_url, lang, f'/concepts/topics/{slug}/', title, description, content)


def details(base, site_url, lang, question, prev, following, ready):
    number = question['id']
    route = f'/concepts/questions/{number}/'
    topic, topic_name, _ = TOPICS[lang]['chapters'][question['chapter'] - 1]
    bread = breadcrumb(lang, tail=f'<a href="../../topics/{topic}/">{escape(topic_name)}</a>')
    if lang == 'en' and number not in ENGLISH:
        note = 'This concept is currently available in Chinese.'
        body = f'''<main id="main" class="concept-shell concept-reading">{bread}<h1>{escape(topic_name)}</h1>
          <p class="concept-answer">{note} <a href="{base}{route}" hreflang="zh-CN">Read in Chinese</a></p></main>'''
        return html_page(base, site_url, lang, route, topic_name, note, body, translated=False)
    title, answer = ENGLISH[number] if lang == 'en' else (question['question'], question['answer'])
    artwork = base + '/assets/concepts' + ('/en' if lang == 'en' else '') + f'/questions/{number}.webp'
    art = (
        f'<a class="concept-art" href="{artwork}">'
        f'<img src="{artwork}" alt="{escape(title)}" width="1200" decoding="async"></a>'
        if number in ready else ''
    )
    if lang == 'en':
        prev = prev if prev in ENGLISH else None
        following = following if following in ENGLISH else None
    labels = LABELS[lang]
    previous = f'<a href="../{prev}/">{labels["prev"]}</a>' if prev else '<span></span>'
    next_item = f'<a href="../{following}/">{labels["next"]}</a>' if following else '<span></span>'
    body = f'''<main id="main" class="concept-shell concept-reading">
      {bread}<h1>{inline(title)}</h1><p class="concept-answer">{inline(answer)}</p>
      {art}<nav class="concept-reading__pager" aria-label="{labels['sequence']}">{previous}{next_item}</nav>
    </main>'''
    translated = number in ENGLISH
    return html_page(base, site_url, lang, route, title, answer, body, translated=translated)


def story(base, site_url, lang, slug, title, description, dialogue):
    path = ('/en' if lang == 'en' else '') + f'/{slug}.png'
    image = base + '/assets/concepts' + path
    with (PUBLISH / ('assets/concepts' + path)).open('rb') as file:
        payload = file.read(24)
    assert payload[:8] == b'\x89PNG\r\n\x1a\n', path
    width, height = (int.from_bytes(payload[offset:offset + 4], 'big') for offset in (16, 20))
    labels = LABELS[lang]
    body = f'''<main id="main" class="concept-shell concept-reading">
      {breadcrumb(lang, '../', labels['location'])}
      <h1>{escape(title)}</h1><p class="concept-answer">{escape(description)}</p>
      <a class="concept-art" href="{image}" aria-label="{labels['original']}"><img src="{image}" alt="{labels['comic']}" aria-describedby="comic-dialogue" width="{width}" height="{height}" decoding="async"></a>
      <p class="sr-only" id="comic-dialogue">{escape(dialogue)}</p>
    </main>'''
    return html_page(base, site_url, lang, f'/concepts/{slug}/', title, description, body)


def credits(base, site_url, lang):
    labels = LABELS[lang]
    link = 'https://github.com/lmy414/ai-chan-sheets'
    character = 'https://space.bilibili.com/4168597'
    repo = 'https://github.com/cocofhu/grasp'
    license_file = f'{base}/LICENSE-grasp.txt'
    if lang == 'en':
        description = 'The comics draw on the chibi characters in the AI-chan character sheets. The archive credits the original artists it could identify and licenses its supplemental work under CC BY-NC-SA 4.0. Some entries have unknown original authors or licenses.'
        source = f'<a href="{link}">AI-chan character sheets and credits</a> · <a href="{character}">ZipZipPipe</a>'
        upstream = f'The Grasp homepage and Help Center come from the <a href="{repo}">Grasp project</a>, under the <a href="{license_file}">MIT License</a>.'
    else:
        description = '漫画里的 Q 版角色参考 AI 娘设定图集。图集将已确认的角色设定署名给原作者，补全内容采用 CC BY-NC-SA 4.0。部分条目的原作者与原图授权在图集中仍记为未知。'
        source = f'<a href="{link}">AI 娘设定图集及版权说明</a> · <a href="{character}">ZipZipPipe（胖次狐）</a>'
        upstream = f'Grasp 主页与帮助中心基于 <a href="{repo}">Grasp 项目</a> 发布，沿用项目的 <a href="{license_file}">MIT 许可证</a>。'
    body = f'''<main id="main" class="concept-shell concept-reading">
      {breadcrumb(lang, '../')}
      <h1>{labels['credits']}</h1><p class="concept-answer">{description}</p>
      <p>{source}</p><p>{upstream}</p>
    </main>'''
    return html_page(base, site_url, lang, '/concepts/credits/', labels['credits'], description, body)


def install_upstream(source, revision, base):
    assert (source / 'index.html').is_file(), source
    shutil.copytree(source, PUBLISH, dirs_exist_ok=True, ignore=shutil.ignore_patterns('CNAME'))
    upstream_css = (source / 'css/site.css').read_text()
    mobile_css = (ROOT / 'site/header-responsive.css').read_text()
    write(PUBLISH / 'css/site.css', upstream_css + '\n' + mobile_css)
    for original in source.rglob('*.html'):
        file = PUBLISH / original.relative_to(source)
        doc = file.read_text()
        lang = 'en' if file.relative_to(PUBLISH).parts[0] == 'en' else 'zh-CN'
        link = base + prefixed(lang, '/concepts/')
        item = f'<a href="{link}">{LABELS[lang]["title"]}</a>'
        help_link = re.escape(base + prefixed(lang, '/help/'))
        anchor = r'(<nav class="site-nav"[^>]*>[\s\S]*?<a href="' + help_link + r'"(?: aria-current="true")?>[^<]+</a>)'
        doc, count = re.subn(anchor, r'\g<1>\n        ' + item, doc, count=1)
        assert count == 1, file
        write(file, re.sub(r'(?m)^[ \t]+$', '', doc))
    write(PUBLISH / 'LICENSE-grasp.txt', (DATA / 'upstream-LICENSE').read_text())
    write(PUBLISH / 'upstream-revision.json', json.dumps({'repository': 'https://github.com/cocofhu/grasp', 'revision': revision, 'base': base}, indent=2) + '\n')


def install_art(workbook, lang):
    gallery = PUBLISH / 'assets/concepts'
    sources = workbook / 'images'
    if lang == 'en':
        gallery /= 'en'
        sources /= 'en'
    art = gallery / 'questions'
    for slug in COMICS:
        copy_asset(sources / f'{slug}.png', gallery / f'{slug}.png')
    for number in NUMBERS:
        image = sources / f'grasp-{number}.webp'
        if image.is_file():
            copy_asset(image, art / f'{number}.webp')
    return {number for number in NUMBERS if (art / f'{number}.webp').is_file()}


def build_locale(base, site_url, lang, ready):
    folder = PUBLISH / prefixed(lang, '/concepts').lstrip('/')
    index = {'total': len(QUESTIONS), 'illustrated': len(ready), 'images': [number for number in NUMBERS if number in ready]}
    write(folder / 'images.json', json.dumps(index, separators=(',', ':')) + '\n')
    write(folder / 'index.html', catalog(base, site_url, lang))
    assert sorted(chapter for _, _, _, members in TOPICS[lang]['groups'] for chapter in members) == list(range(1, 26))
    for chapter_number, chapter in enumerate(TOPICS[lang]['chapters'], start=1):
        items = [item for item in QUESTIONS if item['chapter'] == chapter_number]
        assert len(items) == 20
        write(folder / f'topics/{chapter[0]}/index.html', topic_page(base, site_url, lang, chapter, items, ready))
        for i, item in enumerate(items):
            prev = items[i - 1]['id'] if i else None
            following = items[i + 1]['id'] if i + 1 < len(items) else None
            write(folder / f'questions/{item["id"]}/index.html', details(base, site_url, lang, item, prev, following, ready))
    for item in comic_text(lang):
        write(folder / f'{item[0]}/index.html', story(base, site_url, lang, *item))
    write(folder / 'credits/index.html', credits(base, site_url, lang))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, required=True, help='Workspace holding the finished images')
    parser.add_argument('--upstream', type=Path, help='Compiled pristine Grasp public/ directory')
    parser.add_argument('--revision', help='Grasp source commit used to build --upstream')
    parser.add_argument('--base', default='/grasp-site')
    parser.add_argument('--site-url', default='https://cocofhu.github.io/grasp-site')
    args = parser.parse_args()
    base, site_url = args.base.rstrip('/'), args.site_url.rstrip('/')
    assert [q['id'] for q in QUESTIONS] == NUMBERS
    assert [chapter[0] for chapter in TOPICS['en']['chapters']] == [chapter[0] for chapter in TOPICS['zh-CN']['chapters']]
    if args.upstream:
        if not args.revision or not re.fullmatch(r'[0-9a-f]{40}', args.revision):
            parser.error('--upstream requires a 40-character --revision')
        install_upstream(args.upstream, args.revision, base)
    assert json.loads((PUBLISH / 'upstream-revision.json').read_text())['base'] == base
    gallery = PUBLISH / 'assets/concepts'
    generated = args.assets / '.build/site-assets'
    for name in ('q-why-sandbox-panels.webp', 'q-e2b-sandbox-panels.webp', 'concept-chinese.woff2'):
        copy_asset(generated / name, gallery / name)
    zh_ready = install_art(args.assets, 'zh-CN')
    for number in zh_ready:
        thumb = generated / 'thumbs' / f'{number}.webp'
        copy_asset(thumb, gallery / 'thumbs' / thumb.name)
    en_ready = install_art(args.assets, 'en')
    assert en_ready <= zh_ready and en_ready <= ENGLISH.keys()
    for lang, ready in (('zh-CN', zh_ready), ('en', en_ready)):
        build_locale(base, site_url, lang, ready)
    copy_asset(ROOT / 'site/concept-library.css', PUBLISH / 'css/concept-library.css')
    print(f'{len(QUESTIONS)} concepts, {len(zh_ready)} original illustrations, {len(ENGLISH)} translated concepts, {len(en_ready)} English illustrations')


if __name__ == '__main__':
    main()
