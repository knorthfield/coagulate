# Coagulate

A small static site generator, written in [Blood](https://github.com/anomalyco/blood). It builds
quarterdeck.co.uk from Markdown files and templates.

| Package | What it does |
|---|---|
| `coagulate` | The command: reads the content, renders the pages, writes the site |
| `plasma` | The template language: a strict subset of Jinja2 |

## Use it

```sh
coagulate build                    # writes build_local/
coagulate build --env production   # writes build_production/, with the values of [env.production.site]
coagulate watch                    # builds again after each change
```

| Path in the site | Result |
|---|---|
| `coagulate.toml` | `[site]` values, `publish`, `[collections.<name>]`, `[env.<name>.site]` |
| `source/about.md` | `/about/`, with the template that `layout` in its front matter names. No `layout`: no page |
| `source/_<name>/*.md` | The collection `<name>`: a page for each item if the collection has a `layout` |
| `source/` other files | Copied. Names that start with `_` or `.` are not, unless `publish` lists them |
| `templates/pages/about.html` | `/about/`. `404.html` and names such as `sitemap.xml` stay as they are |
| `data/stats.json` | `data.stats` in the templates |

- An item with `draft: true`, or with a `date` after today (UTC), stays out of the build.
- All templates and macros see `site`, `data`, `page` and each collection by its name.
- `page` has the front matter, and `url`, `path`, `slug` and `content` (Markdown pages only).
- An error stops the build before any output changes. It names the file and the line.
- A build removes the files in the output folder that it did not make.

### Plasma and Jinja2

Plasma has: `extends`, `block`, `include`, `from .. import`, `macro`, `call`, `set`, `if`, `for`, comments and `-`
trimming. The filters are in `plasma/filters.blood`. These points are different from Jinja2:

- To print a missing value is an error. A test in `if` or `default` is allowed.
- A macro call with a missing argument is an error, if the parameter has no default.
- `date` is an added filter, with the letters of PHP: `{{ page.date | date("j F Y") }}`.

## Work on it

Blood 0.0.22 and Clang 16 or newer must be installed. `workspace.blood` pins the compiler version.

```sh
blood check && blood lint && blood test
blood build coagulate.main -o coagulate.bin
install -m 755 coagulate.bin ~/.local/bin/coagulate
```

`plasma/jinja_tests.blood` compares Plasma with the real Jinja2. To add a case, change
`tools/make-jinja-tests.py` and run it (it needs Python and Jinja2).
