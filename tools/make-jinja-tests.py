"""Render each case with the real Jinja2 and write plasma/jinja_tests.blood.

Run this after you change a case: python3 tools/make-jinja-tests.py
"""
import datetime, json, os
import jinja2

DATA = {
    "site": {"name": "Tom & Jerry's", "office": {"town": "Harrogate"}, "topics": {"skills": {"href": "/s/", "text": "Skills"}}},
    "page": {"title": 'A "quoted" <b>title</b>', "draft": False, "count": 7, "none": None, "date": "2026-02-01"},
    "items": ["one", "two", "three", "four", "five"],
    "empty": [],
    "people": [
        {"name": "Ann", "topic": "skills", "role": "Lead", "star": True},
        {"name": "Bob", "topic": "quotes"},
        {"name": "Cat", "topic": "skills", "role": "", "star": False},
    ],
}

UI = """{% macro icon(name, class="") %}<svg class="{{ class }}">{% include "icons/" ~ name %}</svg>{% endmacro %}
{% macro button(href, color="stone") %}{% set colors = {"purple": "bg-purple", "stone": "bg-stone"} %}<a href="{{ href }}" class="{{ colors[color] | default("bg-none") }}">{{ caller() }}{{ icon("star", class="size-5") }}</a>{% endmacro %}
{% macro site_name() %}{{ site.name }}{% endmacro %}
{% macro maybe() %}[{% if caller %}{{ caller() }}{% endif %}]{% endmacro %}"""

BASE = """{% block banner %}{% endblock %}<h1>{% block title %}Base{% endblock %}</h1>{% if has_nav %}NAV{% else %}none{% endif %}
{% block body %}<p>{% block inner %}inner{% endblock %}</p>{% endblock %}
"""

CASES = {
    "text and escapes": "Hi {{ site.name }} {{ page.title }} £ é",
    "a last new line is removed": "a\n\nb\n\n",
    "literals": "{{ 1 }} {{ 'a' }} {{ \"b'c\" }} {{ 'x\\ny' }} {{ true }} {{ none is defined }}",
    "members and subscripts": "{{ site['office']['town'] }} {{ site.topics[people[0].topic].href }} {{ items[0] }} {{ items[-1] }}",
    "arithmetic": "{{ 1 + 2 * 3 }} {{ (1 + 2) * 3 }} {{ 7 // 2 }} {{ -7 // 2 }} {{ -7 % 3 }} {{ 10 - 4 - 3 }}",
    "join with a tilde": "{{ 'n' ~ 1 ~ site.name }} {{ page.title ~ ('<i>'|safe) }}",
    "comparison": "{{ 1 < 2 }} {{ 2 <= 1 }} {{ 'a' == 'a' }} {{ 'a' != 'b' }} {{ 3 >= 3 }} {{ 'b' > 'a' }} {{ [1, 'a'] == [1, 'a'] }}",
    "logic": "{{ true and false }} {{ '' or 'x' }} {{ not true }} {{ 'a' and 'b' }} {{ not false and true }}",
    "in": "{{ 'one' in items }} {{ 'x' not in items }} {{ 'office' in site }} {{ 'err' in 'Jerry' }}",
    "choice": "{{ 'y' if page.count > 5 else 'n' }}{{ 'only' if false }}{{ 'a' if false else 'b' if false else 'c' }}",
    "if": "{% if page.draft %}a{% elif page.count == 7 %}b{% else %}c{% endif %}{% if empty %}x{% else %}y{% endif %}{% if page.missing %}m{% endif %}",
    "for": "{% for x in items %}{{ loop.index }}/{{ loop.length }}{{ x }}{% if not loop.last %},{% endif %}{% endfor %}",
    "for with first": "{% for x in items %}{% if loop.first %}>{% endif %}{{ loop.index0 * 120 }} {% endfor %}",
    "for with parts": "{% for href, label in [['/', 'Home'], ['/a/', 'A']] %}{{ href }}={{ label }};{% endfor %}",
    "nested for": "{% for row in items | batch(2) %}({% for x in row %}{{ x }}{{ loop.index }}{% endfor %}){{ loop.index }}{% endfor %}",
    "a set in a loop stays in the loop": "{% set x = 1 %}{% for i in items %}{% set x = 2 %}{% endfor %}{{ x }}",
    "a set in an if stays": "{% set x = 1 %}{% if true %}{% set x = 2 %}{% endif %}{{ x }}",
    "slice": "{{ items[:2] | join('-') }} {{ items[3:] | join('-') }} {{ items[1:3] | join }} {{ items[-2:] | join(' ') }} {{ items[4:2] | length }}",
    "default": "{{ page.missing | default('d') }}{{ '' | default('e') }}{{ '' | default('f', true) }}{{ colour | default('g') }}",
    "defined": "{{ page.title is defined }} {{ page.missing is defined }} {{ page.missing is not defined }}",
    "text filters": "{{ ' a ' | trim }}|{{ 'dla-piper & co' | replace('-', ' ') | title }}|{{ 'pURPLE one' | capitalize }}|{{ 'pré' | title }}",
    "length": "{{ items | length }} {{ 'é£a' | length }} {{ site | length }}",
    "join escapes": "{{ ['a&b', '<i>'] | join(' & ') }} {{ ['a&b', '<i>' | safe] | join(' & ') }}",
    "first": "{{ items | first }} {{ (people | first).name }}",
    "selectattr": "{% for p in people | selectattr('topic', 'equalto', 'skills') %}{{ p.name }}{% endfor %} {{ (people | selectattr('name', 'equalto', 'Bob') | first).topic }} {{ people | selectattr('star') | list | length }}",
    "striptags": "{{ '<p>Tom &amp; <b>Jerry</b>\n  &lt;x&gt; <!-- no --> it&#39;s</p>' | striptags }}",
    "safe": "{{ '<b>&amp;</b>' | safe }}",
    "tojson": "{{ {'@type': 'Person', 'name': page.title, 'list': [1, true, none], 'url': 'https://x/' ~ 'y'} | tojson }}{{ 'a\\n\\\\é\\'' | tojson }}",
    "date": "{{ page.date | date('D jS F Y') }} {{ page.date | date('Y-m-d') }} {{ '2024-02-29' | date('c') }} {{ '2025-06-22' | date('D jS') }} {{ '2025-06-13' | date('D jS') }} {{ '2025-06-23' | date('jS') }}",
    "comments and white space": "a {#- x {{ y }} -#} b {%- if true -%} c {%- endif %} d\n{{- 1 -}}\n e {# z #} f",
    "braces that are not tags": "x-data=\"{ a: { b: 1 } }\" { {x} } {",
    "a brace in a tag": "{{ {'a': {'b': 'c'}}['a']['b'] }}{{ '}}' }}",
    "macros": "{% from 'ui.html' import button, icon, site_name, maybe %}{% call button(href='/a?b&c', color='purple') %}Go &rarr; {{ page.count }}{% endcall %}{{ icon('star') }}{{ site_name() }}{% call button('/x', 'odd') %}{% endcall %}{{ maybe() }}{% call maybe() %}{% call maybe() %}in{% endcall %}{% endcall %}",
    "a local macro": "{% macro twice(x) %}{{ x }}{{ x }}{% endmacro %}{{ twice('<') }}{{ twice(twice('a')) }}",
    "include sees local names": "{% set who = 'me' %}{% for i in [1, 2] %}{% include 'part.html' %}{% endfor %}",
    "extends": "{% extends 'base.html' %}{% set has_nav = true %}ignored{% block title %}Child {{ page.count }}{% endblock %}",
    "a set in an if of a child": "{% extends 'base.html' %}{% if page.count %}no{% set has_nav = true %}{% endif %}{% block title %}{{ has_nav }}{% endblock %}",
    "extends with a nested block": "{% extends 'base.html' %}{% block inner %}new{% endblock %}{% block banner %}B{% endblock %}",
    "extends two times": "{% extends 'middle.html' %}{% block content %}deep{% endblock %}",
}

PARTIALS = {"ui.html": UI, "icons/star": "<path/>\n", "base.html": BASE, "part.html": "{{ who }}{{ i }}\n",
            "middle.html": "{% extends 'base.html' %}{% block title %}Middle{% endblock %}{% block body %}<main>{% block content %}{% endblock %}</main>{% endblock %}"}


def php_date(value, letters):
    day = datetime.date.fromisoformat(value)
    suffix = "th" if 11 <= day.day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day.day % 10, "th")
    parts = {"D": day.strftime("%a"), "j": str(day.day), "S": suffix, "F": day.strftime("%B"), "Y": f"{day.year:04}",
             "m": f"{day.month:02}", "d": f"{day.day:02}", "c": f"{value}T00:00:00+00:00"}
    return "".join(parts.get(letter, letter) for letter in letters)


def raw(text):
    hashes = "#"
    while '"' + hashes in text:
        hashes += "#"
    return f'r{hashes}"{text}"{hashes}'


environment = jinja2.Environment(loader=jinja2.DictLoader(PARTIALS), autoescape=True)
environment.policies["json.dumps_kwargs"] = {"sort_keys": False, "ensure_ascii": False}
environment.globals.update(DATA)  # as in Plasma, macros see the data
environment.filters["date"] = php_date

out = ["// Written by tools/make-jinja-tests.py. Do not edit: change the cases there.", "namespace plasma", "",
       f"priv const DATA: str = {raw(json.dumps(DATA, ensure_ascii=False))}", "",
       "/// Render `source` with the shared partials and data.", "fn render_case(source: str) -> str fails { Error, std.json.Bad } {",
       "    let templates = Templates.new()"]
for name, source in PARTIALS.items():
    out.append(f"    templates.add(parse({raw(name)}, {raw(source)})?)")
out += ['    templates.add(parse("case.html", source)?)', '    let data = Value.from_json(std.json.Value.parse(DATA)?)',
        '    let page = data.get_view("page") ?? Value.Null', '    templates.render("case.html", data, page.to_owned())?', "}", ""]
for name, source in CASES.items():
    expected = environment.from_string(source).render()
    out += [f'test "jinja: {name}" {{', f"    assert render_case({raw(source)})? == {raw(expected)}", "}", ""]
path = os.path.join(os.path.dirname(__file__), "..", "plasma", "jinja_tests.blood")
open(path, "w").write("\n".join(out).rstrip("\n") + "\n")
print(f"{len(CASES)} cases")
