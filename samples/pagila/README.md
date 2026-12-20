# Pagila sample (PostgreSQL)

Runs the reference agent against [Pagila](https://github.com/devrimgunduz/pagila),
the PostgreSQL port of MySQL's Sakila sample database: a DVD rental store
with films, actors, customers, rentals and payments. It is small, has real
foreign keys between almost every table, and loads into any local Postgres
in a few seconds.

This sample uses the `pg` source. The foreign keys come through as links
between table concepts, so the bundle is a graph of the database before the
web pass adds anything.

## Prerequisites

- Install the agent with the Postgres extra (from the repo root):
  ```
  python3.13 -m venv .venv
  .venv/bin/pip install --index-url https://pypi.org/simple/ -e .[dev,postgres]
  ```
- A Postgres database with Pagila loaded:
  ```
  createdb pagila
  psql -d pagila -f pagila-schema.sql
  psql -d pagila -f pagila-data.sql
  ```
  The source opens every session read-only, with a 30 second statement
  timeout, so it is safe to point at a database you care about.
- Gemini credentials, as in the other samples.

## Run

```
.venv/bin/python -m reference_agent enrich \
    --source pg \
    --dsn "postgresql://localhost/pagila" \
    --schema public \
    --web-seed-file samples/pagila/seeds.txt \
    --out ./bundles/pagila
```

`--dsn` takes any libpq connection string or URI. Without it, the standard
`PG*` environment variables are used. `--schema` is repeatable and defaults
to `public`. To iterate on a single table, add
`--concept tables/public/film`.

## What you get

A bundle under `./bundles/pagila/` with one `PostgreSQL Schema` doc and one
`PostgreSQL Table` doc per table and view, at `tables/<schema>/<table>.md`.
Table docs list columns, keys and comments, and link to the tables their
foreign keys point at.
