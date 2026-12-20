---
type: Question SQL Pair
title: Which customers have overdue rentals?
description: Customers with a rental out past its due date at a given time, per the overdue rental rule.
tags: [question, rentals, customers]
runtime: postgres
status: stable
generated: { by: "pair-miner/0.1", at: "2026-12-20T00:00:00Z" }
verified:
  - { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

# Question

Which customers have overdue rentals?

Also asked as: "Who hasn't returned their DVDs?", "Late rentals as of
September 1".

# SQL

```sql
SELECT cu.customer_id,
       cu.first_name || ' ' || cu.last_name AS customer,
       cu.email,
       f.title,
       r.rental_date,
       r.rental_date + make_interval(days => f.rental_duration) AS due_date
FROM rental r
JOIN customer cu ON cu.customer_id = r.customer_id
JOIN inventory i ON i.inventory_id = r.inventory_id
JOIN film f ON f.film_id = i.film_id
WHERE r.return_date IS NULL
  AND r.rental_date + make_interval(days => f.rental_duration) < %(as_of)s::timestamptz
ORDER BY due_date
```

`as_of` is the point in time to check. Use the current time when the
question does not give one.

# Uses

- Tables: [rental](../tables/public/rental.md),
  [customer](../tables/public/customer.md),
  [inventory](../tables/public/inventory.md),
  [film](../tables/public/film.md)
- Rules: [overdue rental](../rules/overdue-rental.md)
