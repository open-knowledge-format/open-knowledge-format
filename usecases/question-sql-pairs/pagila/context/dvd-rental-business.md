---
type: Domain Context
title: DVD rental business
description: How the Pagila DVD rental store works, and which tables hold films, stock, rentals, and payments.
tags: [context, rentals]
generated: { by: "human:example", at: "2026-12-20T00:00:00Z" }
---

Pagila is a chain of two DVD rental stores. A **film** is a title in the
catalog ([film](../tables/public/film.md)), and each store holds physical
copies of it ([inventory](../tables/public/inventory.md)). A customer
**rents** one copy at a time ([rental](../tables/public/rental.md)) and
**pays** for it, sometimes in more than one payment
([payment](../tables/public/payment.md)).

Films belong to categories such as Action or Comedy, through
[film_category](../tables/public/film_category.md) and
[category](../tables/public/category.md).

# Vocabulary

- **Store**: a branch. Use `inventory.store_id` to say where a copy was
  rented from. `customer.store_id` is only the customer's home store.
- **Rental**: one copy lent to one customer. It is open while `return_date`
  is null.
- **Revenue**: money received, by when it was paid. See
  [revenue by payment date](../rules/revenue-by-payment-date.md).
