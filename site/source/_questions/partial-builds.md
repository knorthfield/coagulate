---
title: "Does it only rebuild the pages that changed?"
order: 2
---

No. It renders every page, then writes the files that are different. To render less, it would have to keep track of which pages use
which templates, lists and values, and if it missed one you'd have an
undead page walking around your site.
