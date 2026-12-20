# Question and SQL pairs

**This guide shows how to keep the questions people ask of a database, each with the SQL that answers it, as OKF concepts linked to the tables they use.**

A table concept tells an agent what a table holds. It does not tell the agent how the tables are actually used together: which join answers "revenue per store", which date column counts, and which of two `store_id` columns is the right one. Analysts know this, and it is written down in the queries they already run.

A **question and SQL pair** records one of those queries next to the question it answers. Pairs link to the tables they read and to the business rules they follow. An agent that receives a new question finds the closest pair, reuses its joins and filters, and cites it, instead of working the SQL out from the schema.

This needs **no spec change**. A pair is an ordinary concept that uses only keys the spec already defines.

---

## At a glance

````markdown
---
type: Question SQL Pair
title: How much revenue did each store make in a given month?
description: Payments received in one month, per store.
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

# SQL
```sql
SELECT i.store_id, SUM(p.amount) AS revenue FROM payment p ...
```

# Uses
- Tables: [payment](../tables/public/payment.md), [rental](../tables/public/rental.md), ...
- Rules: [revenue by payment date](../rules/revenue-by-payment-date.md)
````

The full example is in [`pagila/`](pagila/), a bundle for the public [Pagila](https://github.com/devrimgunduz/pagila) sample database. Every SQL block in it runs against Pagila.

## Where the boundary sits

| Belongs in the pair | Belongs elsewhere |
| :---- | :---- |
| The question, in the words people use, plus other ways it is asked | What a table or column means: the **table concept** |
| The SQL that answered it, as it was run | Why a number is defined a certain way: a **business rule** concept |
| Links to the tables and rules it uses | The one approved way to compute a published figure: an **Attested Computation** (SPEC §10) |
| Where it came from (`sources`) and whether anyone checked it (`verified`) | Running the SQL: the consumer's executor |

A pair is **evidence of how the data is used**, not a sanctioned definition. Many pairs can answer similar questions in slightly different ways. When one becomes the official answer, promote it (see [Promotion](#promotion-to-an-attested-computation)).

## The concept

| Part | Where | Notes |
| :---- | :---- | :---- |
| `type: Question SQL Pair` | Frontmatter | A convention. Consumers that don't know the type treat it as a generic concept (SPEC §4.1). |
| `title` | Frontmatter | The question itself, so `index.md` files and search results read as a list of questions. |
| `runtime` | Frontmatter | The SQL dialect, with the values from SPEC §10.2 (`postgres`, `bigquery`, ...). |
| `# Question` | Body | The question, then other ways people ask it. Phrasings help retrieval. |
| `# SQL` | Body | One fenced `sql` block. Values that change between runs are named parameters. |
| `# Uses` | Body | Links to every table the SQL reads and every rule it follows. |
| `status`, `generated`, `verified` | Frontmatter | `draft` until a person checks it. See [Trust](#trust). |
| `sources`, `usage_window` | Frontmatter | Where the pair came from, such as a query log entry and how often it ran. |

The section is called `# SQL` and not `# Computation` on purpose. `# Computation` means a sanctioned computation (SPEC §10.3), and a pair is not sanctioned until it is promoted.

## Linking the graph

Links run both ways, so an agent can start from any concept:

```
Domain Context ──▶ tables ◀── Question SQL Pair ──▶ Business Rule
                                    │                     │
                                    └──▶ Attested Computation (once promoted)
```

- A **pair** links to every table it reads and every rule it follows, in `# Uses`.
- A **business rule** lists the pairs that follow it. When a rule changes, those are the pairs to re-check.
- A **domain context** concept explains the business in plain words and links to the main tables. It is where an agent starts when the question uses business vocabulary.
- **Table concepts** use the ids that the reference agent's PostgreSQL source writes (`tables/<schema>/<table>`), so a bundle that the agent generates can take pairs without moving anything.

All links are ordinary Markdown links (SPEC §6), so the viewer draws pairs and rules in the same graph as the tables.

## Trust

Pairs come from people or from a mining process (below), so they vary in quality. The existing trust fields cover this:

- A mined pair starts as `status: draft` with `generated` set to the miner. An agent may use it, but it should say the answer comes from an unverified example.
- A person who checks the SQL and the question adds a `verified` entry and sets `status: stable`. Consumers then derive the human-reviewed tier (SPEC §5.3).
- If a table it uses changes or the rule it follows is updated, set `stale_after` or move the pair back to `draft`.

## Promotion to an Attested Computation

When a pair becomes the agreed way to compute a figure, copy its SQL into an `Attested Computation` concept, declare the parameters, and link the two:

- The computation lists the pair in its `sources`.
- The pair adds the computation to `# Uses`.

The pair stays, because it records the question and its other phrasings. The computation is the contract. See [`computations/revenue-per-store-for-a-month.md`](pagila/computations/revenue-per-store-for-a-month.md). It has no `executor` or `attester` yet, so its values cannot be shown as attested. Adding them works as in the `acme_retail` bundle.

## Mining pairs from a query log (informative)

Most databases already have a record of the questions people ask: their query log. In PostgreSQL, `pg_stat_statements` keeps one row per distinct query shape, with constants replaced by `$1`, `$2`, and so on, plus a call count:

```sql
SELECT queryid, calls, query
FROM pg_stat_statements
WHERE query ILIKE 'select%'
ORDER BY calls DESC
LIMIT 200;
```

Running the revenue query for three different months gives one row:

```
queryid             | calls | query
8862081619266063236 |     3 | SELECT i.store_id, SUM(p.amount) FROM payment p JOIN rental r ...
                    |       |   WHERE p.payment_date >= date_trunc($1, $2::date) ...
```

From there, a miner can:

1. **Filter** out system, migration and ORM queries, and anything that writes.
2. **Name the parameters.** The `$n` placeholders show which values change between runs. Constants that never change (like `'month'` above) go back into the SQL.
3. **Write the question.** A model reads the SQL and the linked table concepts and writes the question it answers, plus other phrasings.
4. **Run it** with sample values in a read-only session. Drop queries that fail or return nothing.
5. **Write the pair** as a `draft` with `generated` set to the miner, a `sources` entry for the log row with `usage_count` set to `calls`, and links to the tables the SQL reads.
6. **Review.** A person verifies the most-used pairs first, since `usage_count` shows which ones matter.

OKF does not define the miner. This section shows that the format can hold what a miner produces.

## What an agent should do

1. Read the bundle's `index.md` and the domain context to learn the vocabulary.
2. Search pairs by `title` and `# Question` phrasings for the closest match to the new question.
3. If an Attested Computation answers it exactly, use that with parameter values only (SPEC §10.5).
4. Otherwise, start from the closest pair's SQL, check it against the rules it links to, and change only what the new question needs.
5. Prefer `stable` pairs to `draft` ones, and say which pair the answer was built from.
6. When a new answer is confirmed, write it back as a new `draft` pair.

## Worked example

[`pagila/`](pagila/) holds:

| Folder | Concepts |
| :---- | :---- |
| `context/` | One Domain Context: how the rental business works |
| `tables/public/` | Seven PostgreSQL Table concepts, trimmed to the columns the questions use |
| `questions/` | Three pairs: one verified and promoted, one verified, one draft |
| `rules/` | Two Business Rules, each linking to the pairs that follow it |
| `computations/` | One Attested Computation promoted from a pair |

To try it, load Pagila into PostgreSQL and run each `# SQL` block with `month = 2022-05-01` and `as_of = 2022-09-01`. The bundle passes `skills/okf-generate/scripts/validate.py --strict`.
