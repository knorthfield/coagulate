---
title: "Strict templates"
date: "2026-12-23"
scene: "net"
description: "An empty space on a page is the worst kind of error."
---

In many template languages, a value that is not there prints as nothing. The build passes, and the visitor finds the error.

In [Stigmata](https://github.com/knorthfield/stigmata), the template language of Coagulate, it stops the build:

```
Build failed: templates/pages/prices.html:3: "price" has no value (for the page prices/index.html)
```

If the value is optional, say so: `{{ page.price | default("ask us") }}`.
