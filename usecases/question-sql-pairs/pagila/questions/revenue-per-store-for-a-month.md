---
type: Question SQL Pair
title: How much revenue did each store make in a given month?
description: Payments received in one month, per store, following the revenue by payment date rule.
tags: [question, revenue, stores]
runtime: postgres
status: stable
generated: { by: "pair-miner/0.1", at: "2026-12-20T00:00:00Z" }
verified:
  - { by: "human:example", at: "2026-12-20T00:00:00Z" }
sources:
  - id: query-log
    resource: postgresql://localhost/pagila#pg_stat_statements/8862081619266063236
    title: Query log entry, run with three different months
    usage_count: 3
usage_window: { from: "2026-12-01T00:00:00Z", to: "2026-12-20T00:00:00Z" }
---

# Question

How much revenue did each store make in a given month?

Also asked as: "What were May's sales by store?", "Store revenue last month".

# SQL

```sql
SELECT i.store_id, SUM(p.amount) AS revenue
FROM payment p
JOIN rental r ON r.rental_id = p.rental_id
JOIN inventory i ON i.inventory_id = r.inventory_id
WHERE p.payment_date >= date_trunc('month', %(month)s::date)
  AND p.payment_date <  date_trunc('month', %(month)s::date) + interval '1 month'
GROUP BY i.store_id
ORDER BY i.store_id
```

`month` is any date in the month. For May 2022 this returns 5716.63 for
store 1 and 5630.65 for store 2.

# Uses

- Tables: [payment](../tables/public/payment.md),
  [rental](../tables/public/rental.md),
  [inventory](../tables/public/inventory.md)
- Rules: [revenue by payment date](../rules/revenue-by-payment-date.md)
- Promoted to: [revenue per store for a month](../computations/revenue-per-store-for-a-month.md)

The query log[^query-log] shows this query ran three times with a different
month each time, which is where the `month` parameter comes from.

[^query-log]: Query log entry, run with three different months
