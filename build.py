"""Render the grammar notes as a static GitHub Pages site."""

import argparse
import json
import re
import shutil
import tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEVELS = {"N3": "JLPT N3", "N2": "JLPT N2", "N0": "补充语法（N0）"}
SOCIAL = {
    "小红书": "https://www.xiaohongshu.com/user/profile/642b0b6f000000001400eda2",
    "B 站": "https://space.bilibili.com/481782510",
    "抖音": "https://www.douyin.com/user/MS4wLjABAAAA1ZxYZLzx2yD9HCxvA5fLQSmA_L2AntzHulU2RfMsDOM",
    "知乎": "https://www.zhihu.com/column/everjapan",
}
RUBY = re.compile(r"\[([^\[\]\n]+)\]\(([^()\n]+)\)")
LANGUAGES = {"zh": ("中文", "zh-CN"), "jp": ("日文", "ja"), "en": ("英文", "en")}


def inline(value, multiline=False):
    if multiline:
        return "<br>\n".join(inline(line.strip()) for line in value.splitlines())
    parts = re.split(r"(\*\*.+?\*\*)", value)
    result = []
    for i, part in enumerate(parts):
        if i % 2:
            part = part[2:-2]
        rendered = []
        start = 0
        for match in RUBY.finditer(part):
            rendered.append(escape(part[start:match.start()]))
            rendered.append(f"<ruby>{escape(match[1])}<rp>（</rp><rt>{escape(match[2])}</rt><rp>）</rp></ruby>")
            start = match.end()
        rendered.append(escape(part[start:]))
        result.append(f"<strong>{''.join(rendered)}</strong>" if i % 2 else "".join(rendered))
    return "".join(result)


def load_notes(source):
    levels = {}
    for path in sorted(source.rglob("grammar_N?.json")):
        level = path.stem.split("_")[1]
        if level in levels:
            raise ValueError(f"Multiple source files for {level}")
        levels[level] = json.loads(path.read_text(encoding="utf-8"))
    if not levels:
        raise ValueError(f"No grammar_N?.json files in {source}")

    entries = {}
    grouped = {}
    for level in sorted(levels, key=lambda n: (n == "N0", -int(n[1:]))):
        grouped[level] = []
        for item in levels[level]:
            key = item["key"]
            if not re.fullmatch(fr"{level}_[a-z0-9_-]+", key) or item["level"] != level or key in entries:
                raise ValueError(f"Invalid or duplicate key: {key}")
            item["route"] = level.lower() + "/" + key.split("_", 1)[1] + "/"
            entries[key] = item
            grouped[level].append(item)
    return grouped, {item["route"].rstrip("/"): item for item in entries.values()}


def label(level):
    return LEVELS.get(level, f"JLPT {level}")


def name(item):
    subtitle = item.get("subtitle")
    suffix = f' <span class="subtitle">（{inline(subtitle)}）</span>' if subtitle else ""
    return inline(item["name"]) + suffix


def page(title, description, content, base, route="", root="./", scripts=""):
    canonical = f'<link rel="canonical" href="{escape(base + route)}">' if base else ""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  {canonical}
  <link rel="icon" href="{root}assets/logo.jpg" type="image/jpeg">
  <link rel="stylesheet" href="{root}assets/site.css">
  {scripts}
</head>
<body>
  <a class="skip" href="#main">跳到正文</a>
  <header class="mast"><div class="wrap mast-inner">
    <a class="brand" href="{root}"><img src="{root}assets/logo.jpg" width="32" height="32" alt="">日系生活家 <span>语法库</span></a>
    <a class="quiet" href="https://everjapan.com/">主站 <span aria-hidden="true">↗</span></a>
  </div></header>
  {content}
  <footer class="wrap footer"><a href="{root}">JLPT 日语语法库</a><span>日系生活家</span></footer>
</body>
</html>
"""


def home(grouped, base):
    total = sum(map(len, grouped.values()))
    options = "".join(f'<option value="{level}">{label(level)}</option>' for level in grouped)
    groups = []
    for level, items in grouped.items():
        rows = []
        for item in items:
            gloss = " / ".join(item["meanings"].get("zh", []))
            terms = " ".join([item["key"], *item.get("tags", []), *item["conjugations"],
                              *(word for terms in item["meanings"].values() for word in terms)])
            rows.append(f"""<li data-terms="{escape(terms)}"><a class="entry" href="{item['route']}">
  <span lang="ja" class="entry-name">{name(item)}</span><span class="entry-gloss">{inline(gloss)}</span><span class="arrow" aria-hidden="true">→</span>
</a></li>""")
        groups.append(f"""<section class="group" data-level="{level}" id="{level.lower()}">
  <h2>{label(level)} <span>{len(items)} 条</span></h2>
  <ul class="entries">{''.join(rows)}</ul>
</section>""")
    socials = "".join(f'<a href="{escape(url)}">{platform} <span aria-hidden="true">↗</span></a>' for platform, url in SOCIAL.items())
    jump = "".join(f'<a href="#{level.lower()}">{label(level)}</a>' for level in grouped)
    content = f"""<main id="main" class="wrap">
  <div class="intro">
    <h1>JLPT 日语语法库</h1>
    <p>从语法接续到日中对照例句，一次查清一个句型。</p>
  </div>
  <section class="follow" aria-labelledby="follow-title">
    <div>
      <h2 id="follow-title">关注日系生活家</h2>
      <p>想继续学日语？关注「日系生活家」，获取更多语法讲解、学习方法和日本文化内容。</p>
      <div class="socials">{socials}</div>
    </div>
    <figure class="wechat-follow">
      <img src="./assets/wechat-qr.png" width="144" height="144" alt="日系生活家微信公众号二维码">
      <figcaption>微信扫码关注公众号</figcaption>
    </figure>
  </section>
  <div class="catalog">
    <div class="filters" hidden>
      <div><label for="query">搜索语法</label><input id="query" type="search" placeholder="语法、中文含义或罗马字" autocomplete="off"></div>
      <div><label for="level">等级</label><select id="level"><option value="">全部等级</option>{options}</select></div>
    </div>
    <noscript><nav aria-label="按等级浏览" class="socials">{jump}</nav></noscript>
    <p id="results" class="result-count" role="status">共 {total} 条语法</p>
    <p id="empty" hidden>没有找到匹配的语法。试试其他关键词或等级。</p>
    {''.join(groups)}
  </div>
</main>"""
    return page("JLPT 日语语法库 | 日系生活家", "按等级查阅 JLPT 日语语法、接续方式和日中对照例句。",
                content, base, scripts='<script src="./assets/search.js" defer></script>')


def section(heading, content, css=""):
    return f'<section class="lesson-section {css}"><h2>{heading}</h2>{content}</section>' if content else ""


def example_row(example):
    text = example.get("jp1") or example.get("jp")
    jp = f'<p class="example-jp" lang="ja">{inline(text, multiline=True)}</p>' if text else ""
    zh = f'<p class="example-zh">{inline(example["zh"], multiline=True)}</p>' if example.get("zh") else ""
    return f"<li>{jp}{zh}</li>" if jp or zh else ""


def detail(item, entries, base, previous, following):
    level = item["level"]
    meanings = []
    for code, (caption, locale) in LANGUAGES.items():
        values = item["meanings"].get(code)
        if values:
            meanings.append(f'<dt>{caption}</dt><dd lang="{locale}">{"；".join(map(inline, values))}</dd>')
    forms = "".join(f'<li lang="ja">{inline(form)}</li>' for form in item["conjugations"] if form)
    explanations = "".join(f"<p>{inline(explanation)}</p>" for explanation in item["explanations"] if explanation)
    selected, extra = [], []
    for example in item["examples"]:
        if row := example_row(example):
            (selected if example.get("selected") else extra).append(row)
    if not selected:
        selected, extra = extra, []
    examples = f'<ol class="examples">{"".join(selected)}</ol>' if selected else ""
    if extra:
        examples += f'<details><summary>展开更多例句（{len(extra)} 条）</summary><ol class="examples" start="{len(selected)+1}">{"".join(extra)}</ol></details>'

    links = []
    for related in item.get("similars", []):
        target = entries.get(related["key"].lower().rstrip("/"))
        caption = inline(related["name"])
        links.append(f'<a lang="ja" href="../../{target["route"]}">{caption} →</a>' if target else f'<span lang="ja">{caption}</span>')
    tags = "".join(f'<span>{inline(tag)}</span>' for tag in item.get("tags", []) if tag)
    sequence = "".join(
        f'<a rel="{rel}" href="../../{neighbor["route"]}"><small>{caption}</small><span lang="ja">{name(neighbor)}</span></a>'
        for neighbor, rel, caption in ((previous, "prev", "← 上一条"), (following, "next", "下一条 →")) if neighbor
    )

    plain = " ".join(filter(None, [item["name"], item.get("subtitle")]))
    summary = "；".join(item["meanings"].get("zh", []))
    sections = (
        section("含义", f'<dl class="meanings">{"".join(meanings)}</dl>' if meanings else "")
        + section("接续", f'<ul class="forms">{forms}</ul>' if forms else "")
        + section("用法说明", explanations, "explanations")
        + section("例句", examples)
        + section("相近语法", f'<div class="related">{"".join(links)}</div>' if links else "")
    )
    content = f"""<main id="main" class="wrap lesson">
  <nav class="crumb" aria-label="当前位置"><a href="../../">语法库</a><span aria-hidden="true">/</span><a href="../../#{level.lower()}">{label(level)}</a></nav>
  <h1 lang="ja">{name(item)}</h1>
  {f'<div class="tags">{tags}</div>' if tags else ''}
  {sections}
  {f'<nav class="sequence" aria-label="同级语法">{sequence}</nav>' if sequence else ''}
</main>"""
    return page(f"{plain} | {label(level)}・日系生活家", f"{plain}：{summary or '语法接续、用法和例句'}",
                content, base, item["route"], "../../")


def build(source, base):
    grouped, entries = load_notes(source)
    output = ROOT / "docs"
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".build-") as directory:
        stage = Path(directory)

        def write(file, content):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("".join(line.rstrip() + "\n" for line in content.splitlines()), encoding="utf-8")

        shutil.copytree(ROOT / "assets", stage / "assets")
        write(stage / ".nojekyll", "")
        write(stage / "index.html", home(grouped, base))
        for items in grouped.values():
            for i, item in enumerate(items):
                write(stage / item["route"] / "index.html",
                      detail(item, entries, base, items[i-1] if i else None, items[i+1] if i+1 < len(items) else None))
        if base:
            urls = "".join(f"<url><loc>{escape(base + route)}</loc></url>\n" for route in ["", *(key + "/" for key in entries)])
            write(stage / "sitemap.xml", f'<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
        if output.exists():
            shutil.rmtree(output)
        stage.rename(output)
    print(f"Generated {len(entries)} grammar pages and a homepage in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", default=ROOT.parent / "jlpt-grammar-notes", type=Path)
    parser.add_argument("--base-url", default="https://everjapan.com/jlpt-grammars/")
    args = parser.parse_args()
    build(args.source, args.base_url.rstrip("/") + "/" if args.base_url else "")
