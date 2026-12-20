---
type: PostgreSQL Table
title: film_category
description: Links each film to its category.
resource: postgresql://localhost/pagila/public/film_category
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per film and category. Each film in Pagila has exactly one category.

Joins: `film_id` → [film](film.md) `film_id`; `category_id` → [category](category.md) `category_id`.

# Schema

- `film_id` integer
- `category_id` integer
