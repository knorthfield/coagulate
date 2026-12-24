---
title: "How do I handle a value that is optional?"
order: 3
---

Keep some in the bank. Give it a fallback in the template: `{{ page.price ?? "ask us" }}`. If there is no fallback and the value is missing, the build stops cold.
