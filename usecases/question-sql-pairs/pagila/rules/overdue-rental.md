---
type: Business Rule
title: Overdue rental
description: A rental is overdue once it has not been returned and is out longer than its film's rental_duration in days.
tags: [rule, rentals]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
verified:
  - { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

A [rental](../tables/public/rental.md) is overdue at a point in time when
`return_date` is null and `rental_date` plus the film's `rental_duration`
days is before that time. `rental_duration` is on
[film](../tables/public/film.md), so the check joins through
[inventory](../tables/public/inventory.md).

Always state the point in time. "Overdue" with no date means "as of now".

Questions that follow this rule:

- [Customers with overdue rentals](../questions/customers-with-overdue-rentals.md)
