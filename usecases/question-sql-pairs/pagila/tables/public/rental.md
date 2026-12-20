---
type: PostgreSQL Table
title: rental
description: One row per copy lent to a customer.
resource: postgresql://localhost/pagila/public/rental
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per rental. `return_date` is null while the copy is still out.

Joins: `inventory_id` → [inventory](inventory.md) `inventory_id`; `customer_id` → [customer](customer.md) `customer_id`.

Referenced by [payment](payment.md).

# Schema

- `rental_id` integer: Primary key.
- `rental_date` timestamptz
- `inventory_id` integer
- `customer_id` integer
- `return_date` timestamptz: Null while the copy is out.
