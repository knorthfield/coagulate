---
title: "Does it do partial builds?"
order: 2
---

No. A partial build must know which pages use each template, each list and each value. If the generator misses one of them, you get an
old page and no error. Coagulate renders all pages, and writes only the files that changed.
