---
title: "Why we made our own generator"
date: "2026-12-22"
scene: "cells"
description: "A large site, a slow build, and a new language."
---

Our company website has more than 2,400 pages, and most of them are Markdown articles. The generator that we had, Jigsaw, is good,
and it took about 12 seconds for each build. That is long when you change one word.

We looked at the well-known generators and took the ideas that we needed: collections from Jigsaw, one program with a TOML file from
Zola, drafts and future dates from Hugo. We left the rest.

The result builds the same site in less than one second. That is fast enough to build all pages each time.
