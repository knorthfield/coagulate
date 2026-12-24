# Coagulate

A small static site generator, written in [Blood](https://github.com/anomalyco/blood). It builds
quarterdeck.co.uk from Markdown files and templates.

| Package | What it does |
|---|---|
| `coagulate` | The command: reads the content, renders the pages, writes the site |
| `plasma` | The template language: a strict subset of Jinja2 |

## Work on it

Blood 0.0.22 and Clang 16 or newer must be installed. `workspace.blood` pins the compiler version.

```sh
blood check && blood lint && blood test
blood build coagulate.main -o coagulate.bin
```

`plasma/jinja_tests.blood` compares Plasma with the real Jinja2. To add a case, change
`tools/make-jinja-tests.py` and run it (it needs Python and Jinja2).
