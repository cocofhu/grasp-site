#!/usr/bin/env python3
"""Assemble the upstream Grasp site and the bilingual concepts pages."""

import argparse
import json
import re
import shutil
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import NamedTuple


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
SPEAKERS = {
    'chatgpt': ('ChatGPT', 'ChatGPT'), 'claude': ('Claude', 'Claude'),
    'deepseek': ('DeepSeek', 'DeepSeek'), 'doubao': ('豆包', 'Doubao'),
    'gemini': ('Gemini', 'Gemini'), 'glm': ('GLM', 'GLM'), 'grok': ('Grok', 'Grok'),
    'kimi': ('Kimi', 'Kimi'), 'minimax': ('MiniMax', 'MiniMax'), 'qwen': ('千问', 'Qwen'),
}
LABELS = {
    'zh-CN': {
        'title': '概念图解',
        'description': '先看看 AI 在哪里改代码，再按主题了解预览、工作流和部署。',
        'summaries': ['在一个工作区删错文件，另一个工作区的副本还在。', 'AI 在独立的 Linux 小电脑里改代码，你在浏览器里看结果。'],
        'cover_lines': ['删错了！', '在这儿测试！'],
        'openings': '沙箱入门漫画', 'read_comic': '阅读漫画', 'directory': '主题目录', 'browse': '浏览主题',
        'jump': '跳到正文', 'home': 'Grasp 主页', 'quick': '快速上手', 'grasp': 'Grasp 源码',
        'source': '本站源码', 'credits': '角色与图源', 'related': '相关链接', 'breadcrumb': '页面位置',
        'location': '沙箱漫画', 'comic': '漫画分镜',
        'sequence': '漫画阅读导航', 'prev': '上一篇', 'next': '下一篇', 'prev_chapter': '上一章', 'next_chapter': '下一章',
        'browse_again': '继续浏览', 'docs': '文档', 'help': '帮助中心', 'about': '项目与图源',
        'copy': '复制', 'copied': '已复制',
        'copy_error': '无法访问剪贴板，请手动选择并复制。',
    },
    'en': {
        'title': 'Concept Comics',
        'description': 'See where an agent changes code, then explore previews, workflows, and deployment.',
        'summaries': ['Delete a file in one workspace and the other still has its own copy.', 'The agent works in its own Linux machine. You check the result in your browser.'],
        'cover_lines': ['Wrong file!', 'Tests run here!'],
        'openings': 'Sandbox introductions', 'read_comic': 'Read comic', 'directory': 'Topic directory', 'browse': 'Browse topics',
        'jump': 'Skip to content', 'home': 'Grasp home', 'quick': 'Quickstart', 'grasp': 'Grasp source',
        'source': 'Site source', 'credits': 'Characters and sources', 'related': 'Related links', 'breadcrumb': 'Page location',
        'location': 'Sandbox comics', 'comic': 'Comic panels',
        'sequence': 'Comic navigation', 'prev': 'Previous comic', 'next': 'Next comic', 'prev_chapter': 'Previous chapter', 'next_chapter': 'Next chapter',
        'browse_again': 'Keep exploring', 'docs': 'Documentation', 'help': 'Help Center', 'about': 'Project and credits',
        'copy': 'Copy', 'copied': 'Copied',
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


def numbered_stories():
    stories = {}
    for file in sorted((DATA / 'comics').glob('*.json')):
        group = json.loads(file.read_text())
        assert not stories.keys() & group.keys(), file
        stories.update(group)
    assert stories.keys() <= set(NUMBERS)
    for number, edition in stories.items():
        assert len(edition['title']) == 2 and all(edition['title']), number
        assert 3 <= len(edition['panels']) <= 4, number
        for frame in edition['panels']:
            assert len(frame['alt']) == 2 and all(frame['alt']), number
            for speaker, zh, en in frame['say']:
                assert speaker in SPEAKERS and zh and en, number
            assert frame['say'] or frame.get('evidence'), number
            if evidence := frame.get('evidence'):
                assert len(evidence['label']) == 2 and all(evidence['label']), number
                assert evidence['lines'] and all(len(pair) == 2 and all(pair) for pair in evidence['lines']), number
    return stories


NUMBERED_STORIES = numbered_stories()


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


def opening_comics(lang):
    name = 'opening-comics-en.md' if lang == 'en' else 'opening-comics.md'
    copy = (DATA / name).read_text()
    sections = re.split(r'^## (.+)\n', copy, flags=re.M)[3:]
    assert len(sections) == 4, name
    for i, slug in enumerate(COMICS):
        title, body = sections[i * 2:i * 2 + 2]
        parts = re.findall(r'^\*\*(.+)\*\*\n\n([^\n]+)', body, flags=re.M)
        assert len(parts) == 5, title
        speaker_ids = {names[lang == 'en']: key for key, names in SPEAKERS.items()}
        dialogue = [(speaker_ids[label.split(' · ')[1]], words) for label, words in parts[1:4]]
        effects = (
            ['DeepSeek 和 Claude 分别拿到同一个项目的工作副本。', 'Claude 在自己的工作台删错了文件，DeepSeek 手里的另一份仍然完好。', 'Claude 在原工作台恢复文件，测试显示通过。'],
            ['DeepSeek 在自己的笔记本上启动任务。', '模板旁的一台独立虚拟机里，Claude 用终端处理项目文件。', 'DeepSeek 在自己的浏览器导出两行订单，Claude 的应用仍在远端运行。'],
        ) if lang != 'en' else (
            ['DeepSeek and Claude each receive a working copy of the same project.', 'Claude deletes the wrong file at her desk. DeepSeek holds up her intact copy.', 'Claude restores the file at the same workbench and her test passes.'],
            ['DeepSeek starts the task from her laptop.', 'Beside the template, Claude uses a terminal to work on project files inside a separate virtual machine.', 'DeepSeek exports two order rows in her browser while the application keeps running remotely.'],
        )
        panels = [{'alt': alt, 'say': [(speaker, text.strip('「」“”'))]} for alt, (speaker, text) in zip(effects[i], dialogue, strict=True)]
        links = re.findall(r'\[([^]]+)\]\(([^)]+)\)', body)
        yield slug, title, LABELS[lang]['summaries'][i], panels, parts[4][1], parts[0][1], links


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
    lettering = f'\n  <script src="{base}/js/comic-lettering.js" defer></script>' if 'class="concept-panels"' in content else ''
    catalog_assets = (f'\n  <link rel="stylesheet" href="{base}/css/concept-index.css">'
                      f'\n  <script src="{base}/js/concept-index.js" defer></script>') if route == '/concepts/' else ''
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
  <link rel="stylesheet" href="{base}/css/concept-library.css?v=reader">{lettering}{catalog_assets}
  <noscript><style>[data-search-open] {{ display: none; }}</style></noscript>
  <script src="{base}/js/locale.js" defer></script>
  <script src="{base}/js/docs.js" defer></script>
</head>
<body class="concept-page" data-copy="{labels['copy']}" data-copied="{labels['copied']}" data-copy-error="{labels['copy_error']}">
  <a class="skip-link" href="#main">{labels['jump']}</a>
  {header}
  {content}
  <footer class="concept-footer"><div class="concept-footer__inner">
    <a class="brand" href="{locale_base}/" aria-label="{labels['home']}"><img src="{base}/assets/logo-mark.svg" width="32" height="32" alt="">Grasp</a>
    <nav class="concept-footer__links" aria-label="{labels['related']}">
      <div><h2>{labels['docs']}</h2>
        <a href="{locale_base}/help/">{labels['help']}</a><a href="{locale_base}/guide/quick-start/">{labels['quick']}</a></div>
      <div><h2>{labels['about']}</h2>
        <a href="https://github.com/cocofhu/grasp">{labels['grasp']}</a><a href="https://github.com/cocofhu/grasp-site">{labels['source']}</a>
        <a href="{locale_base}/concepts/credits/">{labels['credits']}</a></div>
    </nav>
  </div></footer>
  {search}
</body>
</html>
'''


def settings_heading(title, description):
    return f'''<div class="concept-settings-heading"><span class="concept-emblem" aria-hidden="true"><i></i></span>
      <div><h1>{escape(title)}</h1><p>{escape(description)}</p></div></div>'''


def settings_row(href, title, number):
    return f'''<li class="concept-settings-row" data-concept-id="{number}">
      <a href="{href}"><div class="concept-settings-copy"><strong>{inline(title)}</strong></div></a>
    </li>'''


def breadcrumb(lang, href='../../', tail=''):
    names = LABELS[lang]
    trailing = '<span aria-hidden="true"> / </span>' + tail if tail else ''
    return f'<nav class="concept-breadcrumb" aria-label="{names["breadcrumb"]}"><a href="{href}">{names["title"]}</a>{trailing}</nav>'


def catalog(base, site_url, lang):
    labels = LABELS[lang]
    title, description = labels['title'], labels['description']
    covers = []
    for (slug, name, summary, panels, *_), line in zip(opening_comics(lang), labels['cover_lines'], strict=True):
        covers.append(f'''<a class="catalog-cover" data-story="{slug}" href="{slug}/" aria-labelledby="cover-{slug}" aria-describedby="intro-{slug}">
          <div class="catalog-cover__copy">
            <h2 id="cover-{slug}">{escape(name)}</h2>
            <p id="intro-{slug}">{escape(summary)}</p>
            <span class="catalog-cover__read"><i class="catalog-icon" data-icon="book" aria-hidden="true"></i>{labels['read_comic']}</span>
          </div>
          <figure class="catalog-cover__frame">
            <img src="{base}/assets/concepts/panels/{slug}/2.webp" alt="{escape(panels[1]['alt'])}" width="900" height="900" decoding="async">
            <figcaption>{escape(line)}</figcaption>
          </figure>
        </a>''')
    links, groups = [], []
    for slug, group, summary, members in TOPICS[lang]['groups']:
        links.append(f'''<a id="tab-{slug}" href="#{slug}"><i class="catalog-icon" data-icon="{slug}" aria-hidden="true"></i>{escape(group)}</a>''')
        rows = []
        for chapter in members:
            topic, name, detail = TOPICS[lang]['chapters'][chapter - 1]
            rows.append(f'''<li><a href="topics/{topic}/"><strong>{escape(name)}</strong><span>{escape(detail)}</span></a></li>''')
        groups.append(f'''<section class="directory-group" id="{slug}" aria-labelledby="title-{slug}">
          <header><h3 id="title-{slug}">{escape(group)}</h3><p>{escape(summary)}</p></header>
          <ul>{''.join(rows)}</ul>
        </section>''')
    content = f'''<main id="main" class="concept-index">
      <div class="catalog-intro"><div class="catalog-wrap">
        <header class="catalog-masthead"><div><h1>{escape(title)}</h1><p>{escape(description)}</p></div>
          <a class="catalog-jump" href="#topics"><i class="catalog-icon" data-icon="list" aria-hidden="true"></i>{labels['browse']}</a>
        </header>
        <section class="catalog-covers" aria-label="{labels['openings']}">{''.join(covers)}</section>
      </div></div>
      <section class="catalog-directory" id="topics" aria-labelledby="directory-title"><div class="catalog-wrap directory-layout">
        <div class="directory-sidebar"><h2 id="directory-title">{labels['directory']}</h2>
          <nav class="directory-links" aria-labelledby="directory-title">{''.join(links)}</nav>
        </div>
        <div class="directory-groups">{''.join(groups)}</div>
      </div></section>
    </main>'''
    return html_page(base, site_url, lang, '/concepts/', title, description, content)


def topic_page(base, site_url, lang, chapter, items, boarded, group, navigation):
    slug, title, description = chapter
    rows = []
    for item in items:
        number = item['id']
        if lang == 'en' and number not in ENGLISH:
            continue
        item_title = ENGLISH[number][0] if lang == 'en' else item['question']
        if number in boarded:
            item_title = NUMBERED_STORIES[number]['title'][lang == 'en']
        rows.append(settings_row(f'../../questions/{number}/', item_title, number=number))
    content_list = f'<ul class="concept-settings-section concept-settings-rows" aria-label="{escape(title)}">{"".join(rows)}</ul>' if rows else ''
    fallback = f'<p><a href="{base}/concepts/topics/{slug}/" hreflang="zh-CN">Read the full topic in Chinese</a></p>' if len(rows) < len(items) else ''
    content = f'''<main id="main" class="concept-shell concept-settings">
      {breadcrumb(lang, f'../../#{group}')}
      {settings_heading(title, description)}
      {content_list}{fallback}{navigation}
    </main>'''
    return html_page(base, site_url, lang, f'/concepts/topics/{slug}/', title, description, content)


def local_panels(edition, lang):
    loc = lang == 'en'
    for frame in edition['panels']:
        panel = {
            'alt': frame['alt'][loc],
            'say': [(speaker, en if loc else zh) for speaker, zh, en in frame['say']],
        }
        if evidence := frame.get('evidence'):
            panel['evidence'] = evidence['label'][loc], [pair[loc] for pair in evidence['lines']]
        if screen := frame.get('screen'):
            panel['screen'] = screen
        yield panel


@lru_cache(maxsize=1)
def lettering_data():
    return json.loads((DATA / 'lettering.json').read_text())


def rectangles(boxes):
    return ';'.join(','.join(str(value) for value in box) for box in boxes)


def panel_grid(base, lang, slug, panels):
    frames = []
    panel_width, panel_height = (900, 900) if slug in COMICS else (900, 600)
    placements = lettering_data()['panels'][slug]
    for index, (frame, placement) in enumerate(zip(panels, placements, strict=True), start=1):
        src = f'{base}/assets/concepts/panels/{slug}/{index}.webp'
        voices = []
        spots = placement.get('spots', [None] * len(frame['say']))
        for (speaker, line), face, spot in zip(frame['say'], placement['voices'], spots, strict=True):
            name = SPEAKERS[speaker][lang == 'en']
            side, portrait = 'left', ''
            if face == -1:
                # A voice over a close-up gets an inset from the existing character art.
                image, size, x, y = lettering_data()['portraits'][speaker]
                portrait = (f'<i class="concept-panel__portrait" aria-hidden="true" style="'
                            f'background-image:url({base}/assets/concepts/panels/{image}.webp);'
                            f'background-size:{size}% auto;background-position:{x}% {y}%"></i>')
            else:
                left, _, right, _ = placement['faces'][face]
                side = 'left' if left + right < 100 else 'right'
            separator = ': ' if lang == 'en' else '：'
            hint = f' data-spot="{spot[0]},{spot[1]}"' if spot else ''
            voices.append(f'<div class="concept-panel__balloon" data-face="{face}" data-side="{side}"{hint}>'
                          f'{portrait}<p><span class="sr-only">{escape(name)}{separator}</span>{inline(line)}</p></div>')
        evidence_html = ''
        monitor = ''.join(f'<samp class="concept-monitor" data-style="{escape(tone)}" aria-hidden="true" '
                          f'style="--screen-x:{x}%;--screen-y:{y / 100}">{escape(text)}</samp>'
                          for x, y, tone, text in frame.get('screen', []))
        if evidence := frame.get('evidence'):
            label, lines = evidence
            code = '\n'.join(escape(line) for line in lines)
            evidence_html = f'<figcaption class="concept-panel__evidence"><p>{escape(label)}</p><pre><code>{code}</code></pre></figcaption>'
        loading = ' loading="lazy"' if index > 2 else ''
        frames.append(f'''<li><figure class="concept-panel">
        <div class="concept-panel__scene" data-faces="{rectangles(placement['faces'])}" data-keep="{rectangles(placement.get('keep', []))}" data-detail="{placement['detail']}">
        <img src="{src}" width="{panel_width}" height="{panel_height}" alt="{escape(frame['alt'])}" decoding="async"{loading}>{monitor}
        <svg class="concept-panel__ink" aria-hidden="true" focusable="false"></svg>
        <div class="concept-panel__dialogue">{''.join(voices)}</div></div>{evidence_html}</figure></li>''')
    label = LABELS[lang]['comic']
    return f'<ol class="concept-panels" data-panels="{len(frames)}" aria-label="{label}" role="list">{"".join(frames)}</ol>'


class ReadingEntry(NamedTuple):
    path: str
    title: str
    chapter: str
    group: str
    panel: str = ''


def reading_nav(base, lang, current, previous, following, chapters=False):
    labels = LABELS[lang]
    root = base + prefixed(lang, '/concepts/')
    back = ''
    if previous:
        caption = labels['prev_chapter'] if chapters else labels['prev']
        back = (f'<a class="reader-prev" href="{root}{previous.path}" rel="prev">'
                f'<span>{caption}</span><strong>{inline(previous.title)}</strong></a>')
    contents = (f'<a class="reader-contents" href="{root}#{current.group}">{labels["directory"]}</a>'
                if following else '')
    picture = ''
    if following:
        href, title, relation = root + following.path, following.title, ' rel="next"'
        caption = labels['next_chapter'] if chapters else labels['next']
        if not chapters and following.chapter != current.chapter:
            caption = f'{labels["next_chapter"]} · {following.chapter}'
        if following.panel:
            height = 900 if following.panel in COMICS else 600
            picture = (f'<img src="{base}/assets/concepts/panels/{following.panel}/1.webp" '
                       f'width="900" height="{height}" loading="lazy" decoding="async" alt="">')
    else:
        href, title, relation, caption = root + '#topics', labels['directory'], '', labels['browse_again']
    return f'''<nav class="reader-turn" aria-label="{labels['sequence']}">
      <a class="reader-next" href="{href}"{relation}><div><span>{escape(caption)}</span><strong>{inline(title)}</strong></div>{picture}</a>
      <div class="reader-back">{back}{contents}</div>
    </nav>'''


def book_navigation(base, lang, boarded, groups, openings):
    chapters = TOPICS[lang]['chapters']
    chapter_entries = [ReadingEntry(f'topics/{slug}/', title, title, groups[index]) for index, (slug, title, _) in enumerate(chapters, 1)]
    stories = [ReadingEntry(f'{slug}/', title, LABELS[lang]['location'], 'environment', slug) for slug, title, *_ in openings]
    for item in QUESTIONS:
        number = item['id']
        if lang == 'en' and number not in ENGLISH:
            continue
        chapter = chapter_entries[item['chapter'] - 1]
        title = ENGLISH[number][0] if lang == 'en' else item['question']
        if number in boarded:
            title = NUMBERED_STORIES[number]['title'][lang == 'en']
        stories.append(ReadingEntry(f'questions/{number}/', title, chapter.title, chapter.group, number if number in boarded else ''))
    result = {}
    for entries, is_chapter in ((stories, False), (chapter_entries, True)):
        for index, entry in enumerate(entries):
            previous = entries[index - 1] if index else None
            following = entries[index + 1] if index + 1 < len(entries) else None
            result[entry.path] = reading_nav(base, lang, entry, previous, following, chapters=is_chapter)
    return result


def details(base, site_url, lang, question, boarded, navigation):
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
    explanation = f'<p class="concept-answer">{inline(answer)}</p>'
    if number in boarded:
        edition = NUMBERED_STORIES[number]
        loc = lang == 'en'
        title = edition['title'][loc]
        explanation = panel_grid(base, lang, number, local_panels(edition, lang))
        if lead := edition.get('answer'):
            answer = lead[loc]
            explanation = f'<p class="concept-lead">{inline(answer)}</p>' + explanation
        if signals := edition.get('signals'):
            heading = 'Other startup errors' if loc else '启动时还可能看到的错误'
            rows = ''.join(f'<div><dt>{inline(signal)}</dt><dd>{inline(meaning[loc])}</dd></div>' for signal, meaning in signals)
            explanation += f'<section class="concept-signals"><h2>{heading}</h2><dl>{rows}</dl></section>'
        if afterword := edition.get('afterword'):
            explanation += f'<p class="concept-afterword">{inline(afterword[loc])}</p>'
        if reference := edition.get('reference'):
            route_path, *label = reference
            explanation += f'<p class="concept-reference"><a href="{base}{prefixed(lang, route_path)}">{escape(label[loc])}</a></p>'
    body = f'''<main id="main" class="concept-shell concept-reading">
      {bread}<h1>{inline(title)}</h1>{explanation}{navigation}
    </main>'''
    translated = number in ENGLISH
    return html_page(base, site_url, lang, route, title, answer, body, translated=translated)


def story(base, site_url, lang, slug, title, description, panels, afterword, lead, links, navigation):
    labels = LABELS[lang]
    references = []
    for label, url in links:
        href = base + prefixed(lang, url) if url.startswith('/') else url
        references.append(f'<a href="{escape(href)}">{escape(label)}</a>')
    body = f'''<main id="main" class="concept-shell concept-reading">
      {breadcrumb(lang, '../', labels['location'])}
      <h1>{escape(title)}</h1><p class="concept-lead">{inline(lead)}</p>
      {panel_grid(base, lang, slug, panels)}
      <p class="concept-afterword">{inline(afterword)}</p>
      <p class="concept-reference">{' · '.join(references)}</p>{navigation}
    </main>'''
    return html_page(base, site_url, lang, f'/concepts/{slug}/', title, lead, body)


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
        description = '漫画里的 Q 版角色参考 ai-chan-sheets 角色设定图集。图集将已确认的角色设定署名给原作者，补全内容采用 CC BY-NC-SA 4.0。部分条目的原作者与原图授权在图集中仍记为未知。'
        source = f'<a href="{link}">角色设定图集及版权说明</a> · <a href="{character}">ZipZipPipe（胖次狐）</a>'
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


def install_comic_sheets(source):
    gallery = PUBLISH / 'assets/concepts'
    for language, target in (('zh', gallery), ('en', gallery / 'en')):
        edition = source / language
        for slug in COMICS:
            image = edition / f'{slug}.png'
            if image.is_file():
                copy_asset(image, target / image.name)
        for number in NUMBERS:
            image = edition / f'grasp-{number}.webp'
            if image.is_file():
                copy_asset(image, target / 'questions' / f'{number}.webp')


def install_panels(source):
    board = PUBLISH / 'assets/concepts/panels'
    ready = set()
    episode_lengths = {number: len(edition['panels']) for number, edition in NUMBERED_STORIES.items()}
    episode_lengths.update(dict.fromkeys(COMICS, 3))
    for slug, count in episode_lengths.items():
        names = [f'{index}.webp' for index in range(1, count + 1)]
        if source and all((source / slug / name).is_file() for name in names):
            for name in names:
                copy_asset(source / slug / name, board / slug / name)
        if all((board / slug / name).is_file() for name in names):
            ready.add(slug)
    assert set(COMICS) <= ready, 'Missing the introductory comic panels'
    return ready - set(COMICS)


def build_locale(base, site_url, lang, ready, boarded):
    folder = PUBLISH / prefixed(lang, '/concepts').lstrip('/')
    index = {'total': len(QUESTIONS), 'illustrated': len(ready), 'images': [number for number in NUMBERS if number in ready]}
    write(folder / 'images.json', json.dumps(index, separators=(',', ':')) + '\n')
    write(folder / 'index.html', catalog(base, site_url, lang))
    assert sorted(chapter for _, _, _, members in TOPICS[lang]['groups'] for chapter in members) == list(range(1, 26))
    groups = {chapter: group for group, _, _, members in TOPICS[lang]['groups'] for chapter in members}
    openings = list(opening_comics(lang))
    nav = book_navigation(base, lang, boarded, groups, openings)
    for chapter_number, chapter in enumerate(TOPICS[lang]['chapters'], start=1):
        items = [item for item in QUESTIONS if item['chapter'] == chapter_number]
        assert len(items) == 20
        chapter_path = f'topics/{chapter[0]}/'
        write(folder / chapter_path / 'index.html', topic_page(base, site_url, lang, chapter, items, boarded, groups[chapter_number], nav[chapter_path]))
        for item in items:
            page_path = f'questions/{item["id"]}/'
            write(folder / page_path / 'index.html', details(base, site_url, lang, item, boarded, nav.get(page_path, '')))
    for item in openings:
        page_path = f'{item[0]}/'
        write(folder / page_path / 'index.html', story(base, site_url, lang, *item, navigation=nav[page_path]))
    write(folder / 'credits/index.html', credits(base, site_url, lang))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, help='Workspace holding the previously published single-image files')
    parser.add_argument('--panels', type=Path, help='Prepared WebP panels by episode')
    parser.add_argument('--sheets', type=Path, help='Lettered, standalone comic images in zh/ and en/')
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
    locales = ('zh-CN', 'en')
    if args.assets:
        generated = args.assets / '.build/site-assets'
        for name in ('q-why-sandbox-panels.webp', 'q-e2b-sandbox-panels.webp', 'concept-chinese.woff2'):
            copy_asset(generated / name, gallery / name)
        for lang in locales:
            install_art(args.assets, lang)
    sheets = args.sheets or (args.assets / 'grasp-manga' if args.assets else None)
    if sheets:
        install_comic_sheets(sheets)
    zh_ready, en_ready = [{number for number in NUMBERS if (gallery / prefixed(lang, '/questions').lstrip('/') / f'{number}.webp').is_file()} for lang in locales]
    assert en_ready <= zh_ready and en_ready <= ENGLISH.keys()
    boarded = install_panels(args.panels)
    for lang, ready in (('zh-CN', zh_ready), ('en', en_ready)):
        build_locale(base, site_url, lang, ready, boarded)
    copy_asset(ROOT / 'site/concept-library.css', PUBLISH / 'css/concept-library.css')
    copy_asset(ROOT / 'site/comic-lettering.js', PUBLISH / 'js/comic-lettering.js')
    copy_asset(ROOT / 'site/concept-index.css', PUBLISH / 'css/concept-index.css')
    copy_asset(ROOT / 'site/concept-index.js', PUBLISH / 'js/concept-index.js')
    print(f'{len(QUESTIONS)} concepts, {len(ENGLISH)} translated, {len(boarded)} numbered comic episodes in both languages')


if __name__ == '__main__':
    main()
