#!/usr/bin/env python3
"""Compare Coagulate with other static site generators.

    python3 benchmark.py [--pages 2500] [--rounds 3] [--write ../site/data/benchmark.json]

Each tool that is in PATH (hugo, zola, cobalt, eleventy, jekyll) builds the same site: a number of Markdown articles
in one layout, and a home page with a link to each article, newest first. Before each build, the output and the cache
are removed. The tools take turns, and the result is the median. The work folder is temporary.
"""

import argparse
import json
import random
import shutil
import statistics
import subprocess
import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

WORDS = """blood clot vessel platelet plasma factor thread net cell wall wound heal flow pressure heart valve red white
count sample type donor match iron oxygen carry stop start slow quick thick thin layer skin scar seal bond chain""".split()


def article(index):
    """Front matter values and Markdown: headings, lists, a table, a quote, links, code, and about 500 words."""
    pick = random.Random(index)
    sentence = lambda: " ".join(pick.choices(WORDS, k=12)).capitalize() + "."
    paragraph = lambda: f"{sentence()} **{pick.choice(WORDS)}** and *{pick.choice(WORDS)}*. {sentence()} [{pick.choice(WORDS)}](/posts/post-0/) {sentence()}"
    parts = []
    for _ in range(4):
        parts += [f"## {' '.join(pick.choices(WORDS, k=3)).capitalize()}", paragraph(), paragraph(),
                  "\n".join(f"- {sentence()}" for _ in range(3))]
    parts += ["| Name | Value |\n|---|---|\n| a | 1 |\n| b | 2 |", f"> {sentence()}", "```\nlet x = 1 < 2\n```"]
    title = " ".join(pick.choices(WORDS, k=5)).capitalize()
    return title, date(2026, 1, 1) - timedelta(days=index), "\n\n".join(parts) + "\n"


def page(title, body):
    """The layout, the same for each tool."""
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>{title} | Benchmark</title><link rel="stylesheet" href="/style.css"></head>
<body>
<header><a href="/">Benchmark</a><nav><a href="/">Home</a><a href="/posts/post-0/">First</a></nav></header>
<main>
{body}
</main>
<footer>A test site</footer>
</body>
</html>
"""


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


LIST = '<li><a href="/posts/{slug}/">{title}</a> <time>{date}</time></li>'
row = lambda slug, title, day: LIST.format(slug=slug, title=title, date=day)
ARTICLE = lambda title, day, content: f"<article><h1>{title}</h1><time>{day}</time>\n{content}\n</article>"

LIQUID = {
    "post": page("{{ page.title | escape }}", ARTICLE("{{ page.title | escape }}", '{{ page.date | date: "%-d %B %Y" }}', "{{ content }}")),
    "row": lambda url: '<li><a href="' + url + '">{{ post.title | escape }}</a> <time>{{ post.date | date: "%-d %B %Y" }}</time></li>',
}

TOOLS = {
    "Coagulate": {
        "language": "Blood", "posts": "source/_posts", "output": "build_local", "command": ["coagulate", "build"],
        "files": {
            "coagulate.toml": '[site]\nbase_url = "https://example.com"\n\n[collections.posts]\nlayout = "post.html"\nsort = "-date"\n',
            "templates/post.html": page("{{ page.title }}", ARTICLE("{{ page.title }}", '{{ page.date | date("j F Y") }}', "{{ page.content }}")),
            "templates/pages/index.html": page("Home", "<ul>{% for post in posts %}" + row("{{ post.slug }}", "{{ post.title }}", '{{ post.date | date("j F Y") }}') + "{% endfor %}</ul>"),
        },
    },
    "Hugo": {
        "language": "Go", "posts": "content/posts", "output": "public", "command": ["hugo", "--quiet"],
        "files": {
            "hugo.toml": 'baseURL = "https://example.com"\ntitle = "Benchmark"\ndisableKinds = ["taxonomy", "term", "section", "rss", "sitemap"]\n',
            "layouts/single.html": page("{{ .Title }}", ARTICLE("{{ .Title }}", '{{ .Date.Format "2 January 2006" }}', "{{ .Content }}")),
            "layouts/home.html": page("Home", '<ul>{{ range (where .Site.RegularPages "Section" "posts").ByDate.Reverse }}' + '<li><a href="{{ .RelPermalink }}">{{ .Title }}</a> <time>{{ .Date.Format "2 January 2006" }}</time></li>' + "{{ end }}</ul>"),
        },
    },
    "Zola": {
        "language": "Rust", "posts": "content/posts", "output": "public", "command": ["zola", "build"],
        "files": {
            "config.toml": 'base_url = "https://example.com"\ngenerate_sitemap = false\ngenerate_robots_txt = false\n',
            "content/_index.md": "+++\n+++\n",
            "content/posts/_index.md": '+++\nsort_by = "date"\nrender = false\n+++\n',
            "templates/page.html": page("{{ page.title }}", ARTICLE("{{ page.title }}", '{{ page.date | date(format="%-d %B %Y") }}', "{{ page.content | safe }}")),
            "templates/index.html": page("Home", '{% set posts = get_section(path="posts/_index.md") %}<ul>{% for post in posts.pages %}' + '<li><a href="{{ post.path | safe }}">{{ post.title }}</a> <time>{{ post.date | date(format="%-d %B %Y") }}</time></li>' + "{% endfor %}</ul>"),
        },
    },
    "Cobalt": {
        "language": "Rust", "posts": "posts", "output": "_site", "command": ["cobalt", "build"],
        "files": {
            "_cobalt.yml": 'site:\n  title: Benchmark\n  base_url: https://example.com\nposts:\n  dir: posts\n  default:\n    layout: post.liquid\n    permalink: "/posts/{{slug}}/"\n',
            "_layouts/post.liquid": page("{{ page.title | escape }}", ARTICLE("{{ page.title | escape }}", '{{ page.published_date | date: "%-d %B %Y" }}', "{{ page.content }}")),
            "index.liquid": "---\npermalink: /\n---\n" + page("Home", "<ul>{% for post in collections.posts.pages %}" + LIQUID["row"]("/{{ post.permalink }}").replace("post.date", "post.published_date") + "{% endfor %}</ul>"),
        },
    },
    "Eleventy": {
        "language": "JavaScript", "posts": "posts", "output": "_site", "command": ["eleventy", "--quiet"],
        "files": {
            "eleventy.config.js": 'export default (config) => {\n    config.addCollection("latest", (api) => api.getFilteredByGlob("posts/*.md").reverse());\n    return {markdownTemplateEngine: false};\n};\n',
            "package.json": '{"type": "module"}\n',
            "posts/posts.json": '{"layout": "post.liquid"}\n',
            "_includes/post.liquid": LIQUID["post"].replace("page.title", "title"),
            "index.liquid": page("Home", "<ul>{% for post in collections.latest %}" + LIQUID["row"]("{{ post.url }}").replace("post.title", "post.data.title") + "{% endfor %}</ul>"),
        },
    },
    "Jekyll": {
        "language": "Ruby", "posts": "_posts", "output": "_site", "command": ["jekyll", "build", "--quiet", "--disable-disk-cache"],
        "files": {
            "_config.yml": 'title: Benchmark\npermalink: "/posts/:title/"\ndefaults:\n  - scope: {path: "", type: posts}\n    values: {layout: post}\n',
            "_layouts/post.html": LIQUID["post"],
            "index.html": "---\n---\n" + page("Home", "<ul>{% for post in site.posts %}" + LIQUID["row"]("{{ post.url }}") + "{% endfor %}</ul>"),
        },
    },
}


def make_site(name, tool, root, articles):
    files = dict(tool["files"])
    for index, (title, day, body) in enumerate(articles):
        key = "published_date" if name == "Cobalt" else "date"
        value = f"{day} 00:00:00 +0000" if name == "Cobalt" else day
        prefix = f"{day}-" if name == "Jekyll" else ""
        files[f"{tool['posts']}/{prefix}post-{index}.md"] = f"---\ntitle: {title}\n{key}: {value}\n---\n\n{body}"
    write(root, files)


def build(tool, root):
    for folder in (tool["output"], "resources", ".jekyll-cache"):
        shutil.rmtree(root / folder, ignore_errors=True)
    started = time.perf_counter()
    result = subprocess.run(tool["command"], cwd=root, capture_output=True, text=True)
    seconds = time.perf_counter() - started
    if result.returncode:
        raise SystemExit(f"{tool['command'][0]} failed:\n{result.stdout[-1500:]}{result.stderr[-1500:]}")
    return seconds


def check(name, tool, root, articles):
    """Each tool must do all of the work: each page with its text, and a home page with all links in the correct order."""
    output = root / tool["output"]
    for index in (0, len(articles) // 2, len(articles) - 1):
        text = (output / f"posts/post-{index}/index.html").read_text()
        for part in (f"<h1>{articles[index][0]}</h1>", "<table>", "<blockquote>", "<strong>", "1 &lt; 2", "</footer>", str(articles[index][1].year)):
            assert part in text, f"{name}: page {index} has no {part}"
    pages = len(list(output.glob("posts/*/index.html")))
    home = (output / "index.html").read_text()
    assert pages == len(articles), f"{name}: {pages} pages"
    assert home.count("<li>") == len(articles), f"{name}: {home.count('<li>')} links on the home page"
    assert home.index("post-0/\">", home.index("<ul>")) < home.index("post-1/\">") < home.index(f"post-{len(articles) - 1}/\">"), f"{name}: wrong order"


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--pages", type=int, default=2500)
    options.add_argument("--rounds", type=int, default=3)
    options.add_argument("--write", type=Path)
    options = options.parse_args()

    tools = {name: tool for name, tool in TOOLS.items() if shutil.which(tool["command"][0])}
    print("not installed:", ", ".join(TOOLS.keys() - tools.keys()) or "none")
    articles = [article(index) for index in range(options.pages)]
    with tempfile.TemporaryDirectory(prefix="benchmark-") as folder:
        times = {name: [] for name in tools}
        for name, tool in tools.items():
            make_site(name, tool, Path(folder, name), articles)
            build(tool, Path(folder, name))  # Also warms the file cache.
            check(name, tool, Path(folder, name), articles)
        for _ in range(options.rounds):
            for name, tool in tools.items():
                times[name].append(build(tool, Path(folder, name)))
    results = [{"name": name, "language": tools[name]["language"], "seconds": round(statistics.median(t), 3)} for name, t in times.items()]
    results.sort(key=lambda result: result["seconds"])
    for result in results:
        spread = times[result["name"]]
        print(f"{result['name']:<10} {result['language']:<11} {result['seconds']:7.3f} s   ({min(spread):.3f} to {max(spread):.3f})")
    if options.write:
        options.write.write_text(json.dumps({"pages": options.pages, "rounds": options.rounds, "results": results}, indent=4) + "\n")


main()
