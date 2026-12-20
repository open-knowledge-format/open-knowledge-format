---
type: PostgreSQL Table
title: payment
description: One row per payment a customer made against a rental.
resource: postgresql://localhost/pagila/public/payment
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per payment. A rental can have more than one payment. The table is partitioned by `payment_date`, so filter on it.

Joins: `rental_id` → [rental](rental.md) `rental_id`; `customer_id` → [customer](customer.md) `customer_id`.

# Schema

- `payment_id` integer
- `customer_id` integer
- `rental_id` integer
- `amount` numeric(5,2)
- `payment_date` timestamptz: Partition key.
