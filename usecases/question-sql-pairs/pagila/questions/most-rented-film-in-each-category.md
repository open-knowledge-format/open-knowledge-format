---
type: Question SQL Pair
title: What is the most rented film in each category?
description: The film with the most rentals in each category, with ties kept.
tags: [question, films, categories]
runtime: postgres
status: draft
generated: { by: "pair-miner/0.1", at: "2026-12-20T00:00:00Z" }
---

# Question

What is the most rented film in each category?

Also asked as: "Top film per genre", "Which Action film is rented most?".

# SQL

```sql
WITH counts AS (
  SELECT c.name AS category, f.title, COUNT(*) AS rentals,
         RANK() OVER (PARTITION BY c.name ORDER BY COUNT(*) DESC) AS rnk
  FROM rental r
  JOIN inventory i ON i.inventory_id = r.inventory_id
  JOIN film f ON f.film_id = i.film_id
  JOIN film_category fc ON fc.film_id = f.film_id
  JOIN category c ON c.category_id = fc.category_id
  GROUP BY c.name, f.title
)
SELECT category, title, rentals
FROM counts
WHERE rnk = 1
ORDER BY category
```

Ties are kept, so a category can return more than one film. Animation does
on the sample data.

# Uses

- Tables: [rental](../tables/public/rental.md),
  [inventory](../tables/public/inventory.md),
  [film](../tables/public/film.md),
  [film_category](../tables/public/film_category.md),
  [category](../tables/public/category.md)

This pair is a `draft`. Nobody has verified it yet, so an agent can use it
as a starting point but should say that it is unverified.
