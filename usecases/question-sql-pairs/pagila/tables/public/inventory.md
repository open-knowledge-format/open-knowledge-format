---
type: PostgreSQL Table
title: inventory
description: One row per physical copy of a film, held by one store.
resource: postgresql://localhost/pagila/public/inventory
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per copy. `store_id` is the store that holds the copy, so it is the store a rental happened at.

Joins: `film_id` → [film](film.md) `film_id`.

Referenced by [rental](rental.md).

# Schema

- `inventory_id` integer: Primary key.
- `film_id` integer
- `store_id` integer
