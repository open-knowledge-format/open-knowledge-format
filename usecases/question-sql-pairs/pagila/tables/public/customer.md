---
type: PostgreSQL Table
title: customer
description: One row per customer.
resource: postgresql://localhost/pagila/public/customer
tags: [pagila, table]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

One row per customer. `store_id` is the customer's home store, not where they rented.

Referenced by [rental](rental.md), [payment](payment.md).

# Schema

- `customer_id` integer: Primary key.
- `first_name` text
- `last_name` text
- `email` text
- `store_id` integer: Home store.
