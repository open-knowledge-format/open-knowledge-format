---
type: Attested Computation
title: Revenue per store for a month
description: Sanctioned SQL for payments received in one month, per store, promoted from a verified question and SQL pair.
tags: [revenue, stores]
runtime: postgres
parameters:
  - { name: month, type: date, required: true }
status: stable
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
verified:
  - { by: "human:example", at: "2026-12-20T00:00:00Z" }
sources:
  - id: pair
    resource: /questions/revenue-per-store-for-a-month.md
    title: Question and SQL pair this was promoted from
  - id: rule
    resource: /rules/revenue-by-payment-date.md
    title: Revenue by payment date
---

# Computation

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

Promoted from the [question and SQL pair](../questions/revenue-per-store-for-a-month.md)[^pair]
after review against the [revenue rule](../rules/revenue-by-payment-date.md).[^rule]
Parameters bind as psycopg named parameters.

This concept has no `executor` or `attester` yet, so a consumer must not
show its values as attested (SPEC §10.2). Adding them works the same way as
in the `acme_retail` bundle.

[^pair]: Question and SQL pair this was promoted from
[^rule]: Revenue by payment date
