---
title: "Files"
order: "2"
description: "Where each file goes, and the address that it gets."
---

| Path | Result |
|---|---|
| `coagulate.toml` | The configuration |
| `source/about.md` | The page `/about/`, with the template that `layout` in its front matter names |
| `source/_notes/*.md` | The collection `notes` |
| `source/` other files | Copied as they are |
| `templates/pages/docs.html` | The page `/docs/` |
| `data/speed.json` | `data.speed` in all templates |

- A Markdown file without a `layout` gives no page.
- Files and folders that start with `_` or `.` are not copied. To copy one, put its name in `publish`:
  `publish = ["_headers"]`.
- `404.html` and files such as `sitemap.xml` in `templates/pages/` keep their names.

## What a build changes

Coagulate renders all pages, then writes only the files that changed. It removes the files in the output folder that it did
not make. If one page has a fault, the build stops and the output does not change.
