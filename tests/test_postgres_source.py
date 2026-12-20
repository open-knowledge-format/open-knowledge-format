# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

import pytest

from reference_agent.sources import postgres
from reference_agent.sources.postgres import PostgresSource


class _FakeCursor:
    def __init__(self, conn):
        self.conn = conn
        self.description = None
        self._rows = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=()):
        self.conn.executed.append((sql, params))
        for marker, (columns, rows) in self.conn.responses.items():
            if marker in sql:
                if isinstance(rows, Exception):
                    raise rows
                self.description = [(c,) for c in columns]
                self._rows = rows(params) if callable(rows) else rows
                return
        raise AssertionError(f"unexpected SQL: {sql}")

    def fetchall(self):
        return self._rows


class _FakeConnection:
    def __init__(self, responses, port=5432):
        self.responses = responses
        self.executed = []
        self.info = SimpleNamespace(host="db.example", port=port, dbname="pagila")

    def cursor(self):
        return _FakeCursor(self)


def _pagila_responses():
    tables = {
        ("public", "film"): {
            "relation": (None, 1000),
            "columns": [
                ("film_id", "integer", False, "nextval('film_film_id_seq')", None),
                ("title", "text", False, None, "Film title"),
                ("language_id", "smallint", False, None, None),
            ],
            "constraints": [
                ("p", "film_pkey", ["film_id"], None, None, []),
                ("f", "film_language_id_fkey", ["language_id"], "public", "language", ["language_id"]),
                ("f", "film_studio_fkey", ["language_id"], "other", "studio", ["id"]),
            ],
            "indexes": [("film_pkey", "CREATE UNIQUE INDEX film_pkey ON public.film USING btree (film_id)")],
        },
        ("public", "language"): {
            "relation": ("Spoken languages", -1),
            "columns": [("language_id", "integer", False, None, None)],
            "constraints": [("p", "language_pkey", ["language_id"], None, None, [])],
            "indexes": [],
        },
    }

    def per_table(part):
        return lambda params: tables[tuple(params)][part]

    return {
        "obj_description(n.oid, 'pg_namespace')": (
            ["comment", "owner"], [("Standard public schema", "postgres")]
        ),
        "c.relkind IN": (
            ["schema", "name", "kind"],
            [("public", "film", "r"), ("public", "language", "r"), ("public", "film_list", "v")],
        ),
        "c.reltuples": (
            ["comment", "row_estimate"], lambda p: [tables[tuple(p)]["relation"]]
        ),
        "format_type": (
            ["name", "type", "nullable", "default", "comment"], per_table("columns")
        ),
        "pg_constraint": (
            ["kind", "name", "columns", "ref_schema", "ref_table", "ref_columns"],
            per_table("constraints"),
        ),
        "pg_get_indexdef": (["name", "definition"], per_table("indexes")),
        "LIMIT %s": (["film_id", "title"], [(1, "ACADEMY DINOSAUR")]),
    }


@pytest.fixture
def conn():
    fake = _FakeConnection(_pagila_responses())
    with patch.object(postgres, "_connect", return_value=fake):
        yield fake


def test_lists_schema_and_tables_with_nested_ids(conn):
    src = PostgresSource(dsn="postgresql://db.example/pagila")
    concepts = {c.id: c for c in src.list_concepts()}

    assert ("schemas", "public") in concepts
    film = concepts[("tables", "public", "film")]
    assert film.type == "PostgreSQL Table"
    assert film.resource == "postgresql://db.example/pagila/public/film"
    assert film.hint == {"schema": "public", "table": "film", "kind": "table"}
    assert concepts[("tables", "public", "film_list")].hint["kind"] == "view"
    assert concepts[("schemas", "public")].type == "PostgreSQL Schema"


def test_schemas_are_passed_to_the_table_query(conn):
    PostgresSource(schemas=["public", "sales"]).list_concepts()
    sql, params = conn.executed[0]
    assert "c.relkind IN" in sql
    assert params == (["public", "sales"],)


def test_read_table_returns_columns_keys_and_linkable_foreign_keys(conn):
    src = PostgresSource()
    ref = src.find(("tables", "public", "film"))
    data = src.read_concept(ref)

    assert [c["name"] for c in data["columns"]] == ["film_id", "title", "language_id"]
    assert data["columns"][1]["comment"] == "Film title"
    assert data["primary_key"] == ["film_id"]
    assert data["row_estimate"] == 1000
    assert data["indexes"][0]["name"] == "film_pkey"

    in_bundle, outside = data["foreign_keys"]
    assert in_bundle["references"] == "public.language"
    assert in_bundle["ref_concept_id"] == "tables/public/language"
    # A target outside the selected schemas has nothing to link to.
    assert outside["references"] == "other.studio"
    assert outside["ref_concept_id"] is None


def test_unanalyzed_table_has_no_row_estimate(conn):
    src = PostgresSource()
    data = src.read_concept(src.find(("tables", "public", "language")))
    assert data["row_estimate"] is None
    assert data["comment"] == "Spoken languages"


def test_read_schema_lists_its_tables(conn):
    src = PostgresSource()
    data = src.read_concept(src.find(("schemas", "public")))
    assert data["owner"] == "postgres"
    assert "tables/public/film" in data["tables"]


def test_sample_rows_quotes_identifiers_and_binds_the_limit(conn):
    src = PostgresSource()
    rows = src.sample_rows(src.find(("tables", "public", "film")), n=3)

    assert rows == [{"film_id": 1, "title": "ACADEMY DINOSAUR"}]
    sql, params = conn.executed[-1]
    assert 'FROM "public"."film" LIMIT %s' in sql
    assert params == (3,)


def test_sample_rows_returns_none_on_error(conn):
    conn.responses["LIMIT %s"] = (["x"], RuntimeError("permission denied"))
    src = PostgresSource()
    assert src.sample_rows(src.find(("tables", "public", "film"))) is None


def test_sample_rows_skips_schemas(conn):
    src = PostgresSource()
    assert src.sample_rows(src.find(("schemas", "public"))) is None


def test_non_default_port_is_kept_in_resource():
    fake = _FakeConnection(_pagila_responses(), port=6543)
    with patch.object(postgres, "_connect", return_value=fake):
        src = PostgresSource()
    assert src.find(("schemas", "public")).resource == (
        "postgresql://db.example:6543/pagila/public"
    )


def test_unix_socket_host_is_shown_as_localhost():
    fake = _FakeConnection(_pagila_responses())
    fake.info.host = "/var/run/postgresql"
    with patch.object(postgres, "_connect", return_value=fake):
        src = PostgresSource()
    assert src.find(("schemas", "public")).resource == "postgresql://localhost/pagila/public"


def test_identifiers_become_valid_concept_ids():
    assert postgres._segment("Order Items") == "Order_Items"
    assert postgres._segment("-weird") == "_-weird"
    assert postgres._quote_ident('a"b') == '"a""b"'


def test_cli_builds_postgres_source():
    from reference_agent import cli

    args = cli._parser().parse_args(
        ["enrich", "--source", "pg", "--dsn", "dbname=pagila",
         "--schema", "public", "--schema", "sales", "--out", "/tmp/b"]
    )
    with patch.object(postgres, "_connect") as connect:
        connect.return_value = _FakeConnection(_pagila_responses())
        src = cli._build_source("pg", args)
    connect.assert_called_once_with("dbname=pagila")
    assert src.schemas == ["public", "sales"]
