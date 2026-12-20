---
type: PostgreSQL Table
title: category
description: Film categories such as Action and Comedy.
resource: postgresql://localhost/pagila/public/category
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per category.

Referenced by [film_category](film_category.md).

# Schema

- `category_id` integer: Primary key.
- `name` text
