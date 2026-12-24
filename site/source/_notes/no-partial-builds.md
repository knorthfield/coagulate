---
title: "No partial builds"
date: "2026-12-24"
scene: "drop"
description: "Why we build all pages each time."
---

A partial build must know which pages use each template, each list and each value. One new article can change the home page, a
topic page and the sitemap. If the generator misses one of them, you get an old page and no error.

Coagulate renders all pages, and writes only the files that changed. There is nothing to miss.

If a build takes more than two seconds one day, we will look at this again.
