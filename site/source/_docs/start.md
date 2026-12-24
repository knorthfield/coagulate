---
title: "Start"
order: "1"
description: "Install it, and build your first page."
---

Coagulate has no ready program to download yet. You build it with [Blood](https://github.com/anomalyco/blood) 0.0.22 and
Clang 16 or newer.

```sh
git clone https://github.com/knorthfield/coagulate
cd coagulate
blood pkg fetch
blood build coagulate.main -o coagulate.bin
install -m 755 coagulate.bin ~/.local/bin/coagulate
```

## The smallest site

Make three files.

`coagulate.toml`:

```toml
[site]
name = "My site"
base_url = "https://example.com"
```

`templates/layout.html`:

```html
<!doctype html>
<title>{{ page.title }} | {{ site.name }}</title>
{{ page.content }}
```

`source/index.md`:

```markdown
---
title: Hello
layout: layout.html
---

This is my **first** page.
```

Then build it. The result is in `build_local/`.

```sh
coagulate build
```

## Commands

| Command | What it does |
|---|---|
| `coagulate build` | Builds the site in the current folder |
| `coagulate build --env production` | Builds to `build_production/`, with the values of `[env.production.site]` |
| `coagulate watch` | Builds, then builds again after each change |

Coagulate has no web server. Any server that can show a folder is correct for `build_local/`.
