#!/usr/bin/env python3
"""Publish the upstream site and the independent Grasp concepts library."""

import argparse
import json
import re
import shutil
from functools import lru_cache
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parents[1]
PUBLISH = ROOT / "docs"
BANK = json.loads((ROOT / "data/questions.json").read_text())
QUESTIONS = BANK["questions"]
TOPICS = json.loads((ROOT / "data/topics.json").read_text())
CHAPTERS = TOPICS["chapters"]
NUMBERS = [f"{i:03}" for i in range(1, 501)]


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text)


def copy_asset(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def inline(text):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(text))


def comic_text():
    copy = (ROOT / "data/opening-comics.md").read_text()
    sections = re.split(r"^## (.+)\n", copy, flags=re.M)[3:]
    slugs = ["q-why-sandbox", "q-e2b-sandbox"]
    summaries = ["两次运行各用一份代码。误删文件时，另一份副本仍可打开。", "AI 在一台隔离的 Linux 微虚拟机里运行。你用自己的浏览器打开预览。"]
    assert len(sections) == 4
    for i, slug in enumerate(slugs):
        title, body = sections[i * 2:i * 2 + 2]
        parts = re.findall(r"^\*\*(.+)\*\*\n\n([^\n]+)", body, flags=re.M)
        assert len(parts) == 5, title
        links = re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", body)
        yield slug, title, summaries[i], parts, links


@lru_cache(maxsize=1)
def chrome(base):
    homepage = (PUBLISH / "index.html").read_text()
    header = re.search(r'<header class="site-header">[\s\S]*?</header>', homepage)[0]
    header = header.replace('href="#deploy"', f'href="{base}/#deploy"')
    header = header.replace(f'href="{base}/concepts/"', f'href="{base}/concepts/" aria-current="page"')
    search = re.search(r'<dialog class="search-dialog"[\s\S]*?</dialog>', homepage)[0]
    return header, search


def html_page(base, site_url, route, title, description, content):
    library = f"{base}/concepts/"
    header, search = chrome(base)
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#ffffff">
  <title>{escape(title)} · Grasp</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{site_url}{route}">
  <link rel="icon" href="{base}/assets/logo-mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{base}/css/tokens.css">
  <link rel="stylesheet" href="{base}/css/site.css">
  <link rel="stylesheet" href="{base}/css/concept-library.css">
  <noscript><style>[data-search-open] {{ display: none; }}</style></noscript>
  <script src="{base}/js/locale.js" defer></script>
  <script src="{base}/js/docs.js" defer></script>
</head>
<body class="concept-page" data-copy="复制" data-copied="已复制" data-copy-error="无法访问剪贴板，请手动选择并复制。">
  <a class="skip-link" href="#main">跳到正文</a>
  {header}
  {content}
  <footer class="concept-footer"><div class="concept-shell">
    <nav aria-label="相关链接"><a href="{base}/">Grasp 主页</a><a href="{base}/guide/quick-start/">快速上手</a><a href="https://github.com/cocofhu/grasp">Grasp 源码</a><a href="https://github.com/cocofhu/grasp-site">本站源码</a><a href="{library}credits/">角色与图源</a></nav>
  </div></footer>
  {search}
</body>
</html>
'''


def thumbnail(base, number, alt=""):
    return f'<img src="{base}/assets/concepts/thumbs/{number}.webp" alt="{escape(alt)}" width="280" height="170" loading="lazy" decoding="async">'


def settings_heading(title, description):
    return f'''<div class="concept-settings-heading"><span class="concept-emblem" aria-hidden="true"><i></i></span>
      <div><h1>{escape(title)}</h1><p>{escape(description)}</p></div></div>'''


def settings_row(href, title, description="", art="", number=None):
    text = f"<p>{escape(description)}</p>" if description else ""
    mark = f' data-concept-id="{number}"' if number else ""
    return f'''<li class="concept-settings-row"{mark}>
      <a href="{href}"><div class="concept-settings-copy"><strong>{inline(title)}</strong>{text}</div>{art}</a>
    </li>'''


def catalog(base, site_url):
    title = "概念图解"
    description = "按主题查看 Grasp 的工作方式、运行环境和部署说明。"
    comics = [settings_row(f"{slug}/", name, summary, f'<img src="{base}/assets/concepts/{slug}-panels.webp" alt="" width="1110" height="370" decoding="async">')
              for slug, name, summary, _, _ in comic_text()]
    sections = []
    for slug, group, summary, members in TOPICS["groups"]:
        rows = list(comics) if slug == "environment" else []
        for chapter in members:
            topic, name, detail = CHAPTERS[chapter - 1]
            rows.append(settings_row(f"topics/{topic}/", name, detail))
        sections.append(f'''<section class="concept-settings-section" id="{slug}" aria-labelledby="title-{slug}">
          <header><h2 id="title-{slug}">{escape(group)}</h2><p>{escape(summary)}</p></header>
          <ul class="concept-settings-rows">{''.join(rows)}</ul>
        </section>''')
    content = f'''<main id="main" class="concept-shell concept-settings">
      {settings_heading(title, description)}
      {''.join(sections)}
    </main>'''
    return html_page(base, site_url, "/concepts/", title, description, content)


def topic_page(base, site_url, chapter, items, ready):
    slug, title, description = chapter
    rows = []
    for item in items:
        number = item["id"]
        art = thumbnail(base, number) if number in ready else ""
        rows.append(settings_row(f"../../questions/{number}/", item["question"], art=art, number=number))
    content = f'''<main id="main" class="concept-shell concept-settings">
      <nav class="concept-breadcrumb" aria-label="页面位置"><a href="../../">概念图解</a></nav>
      {settings_heading(title, description)}
      <ul class="concept-settings-section concept-settings-rows" aria-label="{escape(title)}下的概念">{''.join(rows)}</ul>
    </main>'''
    return html_page(base, site_url, f"/concepts/topics/{slug}/", title, description, content)


def details(base, site_url, question, prev, following, ready):
    number, title = question["id"], question["question"]
    route = f"/concepts/questions/{number}/"
    topic, topic_name, _ = CHAPTERS[question["chapter"] - 1]
    art = (
        f'<a class="concept-art" href="{base}/assets/concepts/questions/{number}.webp">'
        f'<img src="{base}/assets/concepts/questions/{number}.webp" alt="{escape(title)}的图解" width="1200" decoding="async"></a>'
        if number in ready else ""
    )
    previous = f'<a href="../{prev}/">上一个概念</a>' if prev else '<span></span>'
    next_item = f'<a href="../{following}/">下一个概念</a>' if following else '<span></span>'
    body = f'''<main id="main" class="concept-shell concept-reading">
      <nav class="concept-breadcrumb" aria-label="页面位置"><a href="../../">概念图解</a><span> / </span><a href="../../topics/{topic}/">{escape(topic_name)}</a></nav>
      <h1>{inline(title)}</h1><p class="concept-answer">{inline(question['answer'])}</p>
      {art}<nav class="concept-reading__pager" aria-label="相邻题目">{previous}{next_item}</nav>
    </main>'''
    return html_page(base, site_url, route, title, question["answer"], body)


def story(base, site_url, slug, title, description, parts, links):
    text = ''.join(f'<div><h2>{escape(label)}</h2><p>{inline(body)}</p></div>' for label, body in parts)
    references = []
    for name, url in links:
        location = urlsplit(url)
        if location.hostname in {"approving-ai.com", "www.approving-ai.com"}:
            url = urlunsplit(("", "", base + location.path, location.query, location.fragment))
        references.append(f'<a href="{escape(url)}">{escape(name)}</a>')
    image = f"{base}/assets/concepts/{slug}.png"
    body = f'''<main id="main" class="concept-shell concept-reading">
      <nav class="concept-breadcrumb" aria-label="页面位置"><a href="../">概念图解</a><span> / </span>沙箱漫画</nav>
      <h1>{escape(title)}</h1><p class="concept-answer">{description}</p>
      <a class="concept-art" href="{image}"><img src="{image}" alt="{escape(title)}三格漫画" width="1500" height="1140" decoding="async"></a>
      <details class="comic-transcript"><summary>阅读完整文字</summary>{text}<p>{' · '.join(references)}</p></details>
    </main>'''
    return html_page(base, site_url, f"/concepts/{slug}/", title, description, body)


def credits(base, site_url):
    body = f'''<main id="main" class="concept-shell concept-reading">
      <nav class="concept-breadcrumb" aria-label="页面位置"><a href="../">概念图解</a></nav>
      <h1>角色与图源</h1>
      <p class="concept-answer">漫画里的 Q 版角色参考 AI 娘设定图集。图集将已确认的角色设定署名给原作者，补全内容采用 CC BY-NC-SA 4.0。部分条目的原作者与原图授权在图集中仍记为未知。</p>
      <p><a href="https://github.com/lmy414/ai-chan-sheets">AI 娘设定图集及版权说明</a> · <a href="https://space.bilibili.com/4168597">ZipZipPipe（胖次狐）</a></p>
      <p>Grasp 主页与帮助中心基于 <a href="https://github.com/cocofhu/grasp">Grasp 项目</a> 发布，沿用项目的 <a href="{base}/LICENSE-grasp.txt">MIT 许可证</a>。</p>
    </main>'''
    return html_page(base, site_url, "/concepts/credits/", "角色与图源", "Grasp 概念图解的角色出处及来源。", body)


def install_upstream(source, revision, base):
    assert (source / "index.html").is_file(), source
    shutil.copytree(source, PUBLISH, dirs_exist_ok=True, ignore=shutil.ignore_patterns("CNAME"))
    for original in source.rglob("*.html"):
        file = PUBLISH / original.relative_to(source)
        doc = file.read_text()
        english = file.relative_to(PUBLISH).parts[0] == "en"
        label = "Concept Comics" if english else "概念图解"
        lang = ' hreflang="zh-CN"' if english else ""
        item = f'<a href="{base}/concepts/"{lang}>{label}</a>'
        anchor = r'(<nav class="site-nav"[^>]*>[\s\S]*?<a href="' + re.escape(base) + r'/(?:en/)?help/"(?: aria-current="true")?>[^<]+</a>)'
        doc, count = re.subn(anchor, r'\g<1>\n        ' + item, doc, count=1)
        assert count == 1, file
        put(file, doc)
    put(PUBLISH / "LICENSE-grasp.txt", (ROOT / "data/upstream-LICENSE").read_text())
    put(PUBLISH / "upstream-revision.json", json.dumps({"repository": "https://github.com/cocofhu/grasp", "revision": revision, "base": base}, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True, help="Workspace holding the finished images")
    parser.add_argument("--upstream", type=Path, help="Compiled pristine Grasp public/ directory")
    parser.add_argument("--revision", help="Grasp source commit used to build --upstream")
    parser.add_argument("--base", default="/grasp-site")
    parser.add_argument("--site-url", default="https://cocofhu.github.io/grasp-site")
    args = parser.parse_args()
    base, site_url = args.base.rstrip('/'), args.site_url.rstrip('/')
    assert [q['id'] for q in QUESTIONS] == NUMBERS
    if args.upstream:
        if not args.revision or not re.fullmatch(r"[0-9a-f]{40}", args.revision):
            parser.error("--upstream requires a 40-character --revision")
        install_upstream(args.upstream, args.revision, base)
    assert json.loads((PUBLISH / "upstream-revision.json").read_text())["base"] == base
    sources = args.assets / "images"
    gallery = PUBLISH / "assets/concepts"
    art = gallery / "questions"
    generated = args.assets / ".build/site-assets"
    for name in ("q-why-sandbox-panels.webp", "q-e2b-sandbox-panels.webp", "concept-chinese.woff2"):
        copy_asset(generated / name, gallery / name)
    for slug, *_ in comic_text():
        copy_asset(sources / f"{slug}.png", gallery / f"{slug}.png")
    for number in NUMBERS:
        image, thumb = sources / f"grasp-{number}.webp", generated / "thumbs" / f"{number}.webp"
        if image.is_file():
            copy_asset(image, art / f"{number}.webp")
            copy_asset(thumb, gallery / "thumbs" / thumb.name)
    ready = {number for number in NUMBERS if (art / f"{number}.webp").is_file()}
    index = {"total": len(QUESTIONS), "illustrated": len(ready), "images": [number for number in NUMBERS if number in ready]}
    put(PUBLISH / "concepts/images.json", json.dumps(index, separators=(',', ':')) + "\n")
    put(PUBLISH / "concepts/index.html", catalog(base, site_url))
    assert sorted(chapter for _, _, _, members in TOPICS["groups"] for chapter in members) == list(range(1, 26))
    for chapter_number, chapter in enumerate(CHAPTERS, start=1):
        items = [item for item in QUESTIONS if item["chapter"] == chapter_number]
        assert len(items) == 20
        put(PUBLISH / f"concepts/topics/{chapter[0]}/index.html", topic_page(base, site_url, chapter, items, ready))
        for i, item in enumerate(items):
            prev = items[i - 1]["id"] if i else None
            following = items[i + 1]["id"] if i + 1 < len(items) else None
            put(PUBLISH / f"concepts/questions/{item['id']}/index.html", details(base, site_url, item, prev, following, ready))
    for item in comic_text():
        put(PUBLISH / f"concepts/{item[0]}/index.html", story(base, site_url, *item))
    put(PUBLISH / "concepts/credits/index.html", credits(base, site_url))
    copy_asset(ROOT / "site/concept-library.css", PUBLISH / "css/concept-library.css")
    print(f"{len(QUESTIONS)} questions, {len(ready)} illustrated, base {base or '/'}")


if __name__ == "__main__":
    main()
