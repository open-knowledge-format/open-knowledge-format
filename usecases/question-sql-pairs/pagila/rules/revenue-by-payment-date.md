---
type: Business Rule
title: Revenue by payment date
description: Revenue is the sum of payment amounts, counted by when it was paid and credited to the store that holds the copy.
tags: [rule, revenue]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
verified:
  - { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

Revenue for a period is `SUM(amount)` over
[payment](../tables/public/payment.md) rows whose `payment_date` falls in the
period. Do not use `rental.rental_date`, because a rental is often paid on a
later day.

Credit revenue to the store that holds the rented copy, which is
`inventory.store_id`, reached through [rental](../tables/public/rental.md)
and [inventory](../tables/public/inventory.md). Do not use
`customer.store_id`, which is only the customer's home store.

Questions that follow this rule:

- [Revenue per store for a month](../questions/revenue-per-store-for-a-month.md)
