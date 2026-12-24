---
title: "Collections"
order: "3"
description: "Lists of notes, people, products or other things."
---

A collection is a folder in `source/` whose name starts with `_`. Tell Coagulate about it in `coagulate.toml`:

```toml
[collections.notes]
layout = "layouts/note.html"
path = "notes"
sort = "-date"
```

- `layout` is the template for each item. Without it, the items get no pages, but you can use them in lists.
- `path` is the first part of the address: `source/_notes/a-clot.md` becomes `/notes/a-clot/`.
- `sort` is a name in the front matter. A `-` puts the highest value first. The order is that of text, so write
  `order: "02"` and not `order: 2`.

All templates see the collection by its name:

```html
{% for note in notes %}
  <a href="{{ note.path }}">{{ note.title }}</a>
{% endfor %}
```

## Drafts and dates

An item with `draft: true` stays out of the build. This is also true for an item with a `date` after today (UTC), so build the
site each day if you write in advance.
