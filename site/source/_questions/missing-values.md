---
title: "What if a value can be missing?"
order: 3
---

Say so in the template: `{{ page.price ?? "ask us" }}`. Without the `??`, the build stops, and tells you the file and the line.
