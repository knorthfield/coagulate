# Coagulate

A small static site generator, written in [Blood](https://blood-lang.org). It makes a site from Markdown
files and templates. We made it for quarterdeck.co.uk: about 2,400 pages in less than one second.

The templates use [Daywalker](https://github.com/knorthfield/daywalker), our template language: components as in Laravel's Blade,
expressions as in Blood.

> **Early software.** We made this for our own website, and it has only what that site needs. Blood is
> pre-alpha, and this tool can change without notice. It publishes the HTML in your Markdown files as it is:
> use it only with content that you trust.

## Install

```sh
mkdir -p ~/.local/bin
curl -fsSL https://github.com/knorthfield/coagulate/releases/latest/download/coagulate-linux-x86_64.tar.gz | tar -xz -C ~/.local/bin coagulate
```

This is for Linux on x86-64. For other computers, change `linux-x86_64` to `linux-arm64` or `macos-arm64` (Apple Silicon).
`~/.local/bin` must be in your `PATH`. The Linux binaries need glibc 2.34 or newer (Ubuntu 22.04, Debian 12). All versions, with their checksums, are on the
[releases page](https://github.com/knorthfield/coagulate/releases). To build it from source, see [Work on it](#work-on-it).

## Use it

```sh
coagulate build                    # writes build_local/
coagulate build --env production   # writes build_production/, with the values of Env "production"
coagulate watch                    # builds again after each change
```

| Path in the site | Result |
|---|---|
| `coagulate.blood` | The values of the site, `publish`, `collections` and `env`. It is data in the syntax of Blood: nothing runs |
| `source/about.md` | `/about/`, with the template that `layout` in its front matter names. No `layout`: no page |
| `source/_<name>/*.md` | The collection `<name>`: a page for each item if the collection has a `layout` |
| `source/` other files | Copied. Names that start with `_` or `.` are not, unless `publish` lists them |
| `templates/components/card.html` | The component `<x-card>` |
| `templates/pages/about.html` | `/about/`. `404.html` and names such as `sitemap.xml` stay as they are |
| `data/stats.json` | `data.stats` in the templates |

- An item with `draft: true`, or with a `date` after today (UTC), stays out of the build.
- All templates and components see `site`, `data`, `page` and each collection by its name.
- `page` has the front matter, and `url`, `path`, `slug` and `content` (Markdown pages only).
- A wrong or missing property of a component is an error, also in a part that no page shows.
- An error stops the build before any output changes. It names the file and the line.
- A build removes the files in the output folder that it did not make.

A configuration with a collection, `coagulate.blood`:

```blood
Site {
    name: "My site"
    base_url: "https://example.com"
    collections: [
        Collection {
            name: "notes"        // the folder source/_notes/
            layout: "note.html"  // templates/note.html. Without it, the items get no pages
            path: "notes"        // /notes/<file name>/
            sort: "-date"        // a name in the front matter; "-" puts the highest value first
        }
    ]
    env: [
        // `coagulate build --env production` replaces these values
        Env { name: "production", site: Site { base_url: "https://www.example.com" } }
    ]
}
```

AI agents: read [`site/source/llms.txt`](site/source/llms.txt). It has all that you need to build a site.

## Work on it

Blood 0.0.22 and Clang 16 or newer must be installed. `workspace.blood` pins the compiler version.

```sh
blood pkg fetch
blood check && blood lint && blood test
blood build coagulate.main -o coagulate.bin
install -m 755 coagulate.bin ~/.local/bin/coagulate
```

`site/` is the website of Coagulate. It has one page, and is also an example. After a change to the
program, build it (`cd site && coagulate build`). `node make-images.mjs` makes its still images again.

`benchmark/` compares Coagulate with Hugo, Zola, Cobalt, Eleventy, Astro and Jekyll. It uses the tools that are in `PATH`:
`blood run benchmark.main -- --pages 2500 --rounds 3`. Add `--write site/data/benchmark.json` to change the numbers on the website.

A push to `main` publishes `site/` on GitHub Pages: https://knorthfield.github.io/coagulate/

To make a release, set `version` in `coagulate/package.blood`, then push a tag with the same number (`v0.2.0`). GitHub builds the binaries for
Linux (x86-64 and arm64) and macOS (arm64).

## Licence

[MIT](LICENSE)
