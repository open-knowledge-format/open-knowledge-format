---
type: PostgreSQL Table
title: film
description: One row per film title in the catalog.
resource: postgresql://localhost/pagila/public/film
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per film title. `rental_duration` is the number of days a rental may last before it is late.

Referenced by [inventory](inventory.md), [film_category](film_category.md).

# Schema

- `film_id` integer: Primary key.
- `title` text
- `rental_duration` smallint: Days a rental of this film may last.
- `rental_rate` numeric(4,2): Price of one rental.
