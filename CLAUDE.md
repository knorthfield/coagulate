# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Coagulate is a static site generator, written in Blood. It makes a site from Markdown files and Daywalker templates.
This is a Blood workspace (`workspace.blood`) with two packages: `coagulate/`, and `benchmark/`, which compares it with other tools.
Do not add Python: use Blood, or a bash script if Blood cannot do it.

## Blood

Blood is new and pre-alpha: do not write it from memory.
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
If `blood` is not found, add it to the path: `export PATH="$HOME/.local/blood:$PATH"`.

## Commands

```sh
blood pkg fetch                                # get the dependencies
blood check && blood lint && blood test        # after each edit (check and test auto-sync disk)
blood test -k "sorts numbers"                  # only the tests with this text in their name
blood build coagulate.main -o coagulate.bin    # git ignores *.bin
install -m 755 coagulate.bin ~/.local/bin/coagulate
(cd site && coagulate build)                   # must build with no fault
```

`blood lint` also gives advice about the dependencies in `.blood/pkgs/`. Ignore that advice: it is not our code.

## After a change to the program

1. Install the new binary and build `site/`, as above.
2. When a feature or a method changes, change `site/source/llms.txt` too. It is the guide for agents that build sites,
   and the full reference for the configuration, the front matter and the templates. Also check the table in `README.md`.

## How a build works

`build()` in `build.blood` does these steps in this order:

1. `parse_config` reads `coagulate.blood`: data in the syntax of Blood (`config_parser.blood`). The `site` of an `Env` replaces values of the site.
2. `load_templates` parses all of `templates/`, then checks all components, also those that no page uses.
3. `load_content` makes the list of pages from three sources: collections (`source/_<name>/`), Markdown files in `source/`
   that have a `layout`, and `templates/pages/`. It also lists the files to copy.
4. `load_globals` makes the values that all templates see: `site`, `data` and each collection.
5. The pages render in parallel, in memory.
6. Only if all pages are correct, the build writes the changed files and removes the files that it did not make.

Keep these rules:

- A fault must not change the output. All checks of content and templates come before the first write.
- Each problem is a `Fault` with a message that names the file, and the line if it is known. The tests compare the messages.
- Configuration, YAML and JSON values all become `daywalker.Value`: this is the one data type for templates.

Coagulate reads and writes files only through `std.sys.Fs`. Thus the tests in `build_tests.blood` build a small site in memory
(`MemFs`, with a fixed clock): `make_site()` makes it, and `fault_with()` gives the fault after one file changes.

## Dependencies

The template language is a separate repository, `knorthfield/daywalker`. `coagulate/package.blood` pins it to a git tag.
A change to the syntax or the methods of the templates belongs there: release a new tag, then change the tag here.

## The website, `site/`

`site/` is the website of Coagulate, and the example for users. Its output, `site/build_local/`, is not in git.

- `source/dither.js` draws the scenes, for the browser (`main.js`) and for `make-images.mjs`. After a change to a scene, run
  `node make-images.mjs` in `site/` to make the still images again.
- `data/benchmark.json` is the output of `blood run benchmark.main -- --write site/data/benchmark.json`. Do not edit the numbers by hand.
- `.github/workflows/site.yml` publishes the site on GitHub Pages after a push to `main`. It uses `coagulate build --env production`.
  The site is in the folder `/coagulate/` there, so each link to a file of the site starts with `{{ site.root }}`.
