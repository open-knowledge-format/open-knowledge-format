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

import re
from typing import Any

from reference_agent.sources.base import ConceptRef, Source

SCHEMA_TYPE = "PostgreSQL Schema"
TABLE_TYPE = "PostgreSQL Table"

# Every session is read-only and every statement is time-boxed, so that the
# agent cannot change the database or hold it up, whatever SQL it is given.
_SESSION_OPTIONS = "-c default_transaction_read_only=on -c statement_timeout=30000"

_RELKINDS = {
    "r": "table",
    "p": "partitioned table",
    "v": "view",
    "m": "materialized view",
    "f": "foreign table",
}

_TABLES_SQL = """
SELECT n.nspname AS schema, c.relname AS name, c.relkind AS kind
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = ANY(%s)
  AND c.relkind IN ('r', 'p', 'v', 'm', 'f')
  AND NOT c.relispartition
ORDER BY n.nspname, c.relname
"""

_SCHEMA_SQL = """
SELECT obj_description(n.oid, 'pg_namespace') AS comment,
       pg_get_userbyid(n.nspowner) AS owner
FROM pg_namespace n
WHERE n.nspname = %s
"""

_RELATION_SQL = """
SELECT obj_description(c.oid, 'pg_class') AS comment,
       c.reltuples::bigint AS row_estimate
FROM pg_class c
WHERE c.oid = (quote_ident(%s) || '.' || quote_ident(%s))::regclass
"""

_COLUMNS_SQL = """
SELECT a.attname AS name,
       format_type(a.atttypid, a.atttypmod) AS type,
       NOT a.attnotnull AS nullable,
       pg_get_expr(d.adbin, d.adrelid) AS default,
       col_description(a.attrelid, a.attnum) AS comment
FROM pg_attribute a
LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum
WHERE a.attrelid = (quote_ident(%s) || '.' || quote_ident(%s))::regclass
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY a.attnum
"""

_CONSTRAINTS_SQL = """
SELECT con.contype AS kind,
       con.conname AS name,
       ARRAY(
         SELECT a.attname FROM unnest(con.conkey) WITH ORDINALITY k(num, ord)
         JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k.num
         ORDER BY k.ord
       ) AS columns,
       fn.nspname AS ref_schema,
       fc.relname AS ref_table,
       ARRAY(
         SELECT a.attname FROM unnest(con.confkey) WITH ORDINALITY k(num, ord)
         JOIN pg_attribute a ON a.attrelid = con.confrelid AND a.attnum = k.num
         ORDER BY k.ord
       ) AS ref_columns
FROM pg_constraint con
LEFT JOIN pg_class fc ON fc.oid = con.confrelid
LEFT JOIN pg_namespace fn ON fn.oid = fc.relnamespace
WHERE con.conrelid = (quote_ident(%s) || '.' || quote_ident(%s))::regclass
  AND con.contype IN ('p', 'u', 'f')
ORDER BY con.contype, con.conname
"""

_INDEXES_SQL = """
SELECT ic.relname AS name, pg_get_indexdef(i.indexrelid) AS definition
FROM pg_index i
JOIN pg_class ic ON ic.oid = i.indexrelid
WHERE i.indrelid = (quote_ident(%s) || '.' || quote_ident(%s))::regclass
ORDER BY ic.relname
"""

_UNSAFE_SEGMENT_CHARS = re.compile(r"[^A-Za-z0-9_.\-]")


def _connect(dsn: str):
    try:
        import psycopg
    except ImportError as e:  # pragma: no cover - depends on the install
        raise SystemExit(
            "The Postgres source needs psycopg. Install it with "
            "`pip install -e .[postgres]`."
        ) from e
    return psycopg.connect(dsn, autocommit=True, options=_SESSION_OPTIONS)


def _segment(name: str) -> str:
    """Turn a Postgres identifier into a valid concept id segment."""
    seg = _UNSAFE_SEGMENT_CHARS.sub("_", name)
    if not seg or not (seg[0].isalnum() or seg[0] == "_"):
        seg = "_" + seg
    return seg


def _quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


class PostgresSource(Source):
    """Reads table and schema metadata from a PostgreSQL database.

    `dsn` is a libpq connection string or URI. When it is empty, libpq
    falls back to the standard PG* environment variables.
    """

    name = "postgres"

    def __init__(self, dsn: str = "", schemas: list[str] | None = None):
        self.schemas = list(schemas or ["public"])
        self.conn = _connect(dsn)
        info = self.conn.info
        host = info.host or "localhost"
        if host.startswith("/"):  # a Unix socket directory, not a hostname
            host = "localhost"
        if info.port and int(info.port) != 5432:
            host = f"{host}:{info.port}"
        self._base_uri = f"postgresql://{host}/{info.dbname}"
        self._concepts_cache: list[ConceptRef] | None = None
        self._table_ids: dict[tuple[str, str], tuple[str, ...]] = {}

    def _query(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            if cur.description is None:
                return []
            names = [col[0] for col in cur.description]
            return [dict(zip(names, row)) for row in cur.fetchall()]

    def _schema_id(self, schema: str) -> tuple[str, ...]:
        return ("schemas", _segment(schema))

    def _table_id(self, schema: str, table: str) -> tuple[str, ...]:
        return ("tables", _segment(schema), _segment(table))

    def list_concepts(self) -> list[ConceptRef]:
        if self._concepts_cache is not None:
            return self._concepts_cache

        concepts: list[ConceptRef] = []
        for schema in self.schemas:
            concepts.append(
                ConceptRef(
                    id=self._schema_id(schema),
                    type=SCHEMA_TYPE,
                    resource=f"{self._base_uri}/{schema}",
                    hint={"schema": schema},
                )
            )

        for row in self._query(_TABLES_SQL, (self.schemas,)):
            schema, table = row["schema"], row["name"]
            concept_id = self._table_id(schema, table)
            self._table_ids[(schema, table)] = concept_id
            concepts.append(
                ConceptRef(
                    id=concept_id,
                    type=TABLE_TYPE,
                    resource=f"{self._base_uri}/{schema}/{table}",
                    hint={
                        "schema": schema,
                        "table": table,
                        "kind": _RELKINDS.get(row["kind"], row["kind"]),
                    },
                )
            )

        self._concepts_cache = concepts
        return concepts

    def read_concept(self, ref: ConceptRef) -> dict[str, Any]:
        if ref.type == SCHEMA_TYPE:
            schema = ref.hint["schema"]
            rows = self._query(_SCHEMA_SQL, (schema,))
            meta = rows[0] if rows else {}
            self.list_concepts()
            return {
                "schema": schema,
                "comment": meta.get("comment"),
                "owner": meta.get("owner"),
                "tables": [
                    "/".join(cid)
                    for (s, _), cid in self._table_ids.items()
                    if s == schema
                ],
            }

        if ref.type == TABLE_TYPE:
            self.list_concepts()
            schema, table = ref.hint["schema"], ref.hint["table"]
            key = (schema, table)
            rel = self._query(_RELATION_SQL, key)
            rel_meta = rel[0] if rel else {}
            constraints = self._query(_CONSTRAINTS_SQL, key)
            primary_key: list[str] = []
            unique: list[list[str]] = []
            foreign_keys: list[dict[str, Any]] = []
            for con in constraints:
                if con["kind"] == "p":
                    primary_key = list(con["columns"])
                elif con["kind"] == "u":
                    unique.append(list(con["columns"]))
                elif con["kind"] == "f":
                    target = self._table_ids.get(
                        (con["ref_schema"], con["ref_table"])
                    )
                    foreign_keys.append(
                        {
                            "name": con["name"],
                            "columns": list(con["columns"]),
                            "references": f"{con['ref_schema']}.{con['ref_table']}",
                            "ref_columns": list(con["ref_columns"]),
                            # The concept to link to, or None when the
                            # target table is outside the selected schemas.
                            "ref_concept_id": "/".join(target) if target else None,
                        }
                    )
            row_estimate = rel_meta.get("row_estimate")
            return {
                "schema": schema,
                "table": table,
                "kind": ref.hint.get("kind"),
                "comment": rel_meta.get("comment"),
                # pg_class.reltuples is -1 for a table that was never analyzed.
                "row_estimate": (
                    row_estimate if row_estimate is not None and row_estimate >= 0 else None
                ),
                "columns": self._query(_COLUMNS_SQL, key),
                "primary_key": primary_key,
                "unique": unique,
                "foreign_keys": foreign_keys,
                "indexes": self._query(_INDEXES_SQL, key),
            }

        raise ValueError(f"Unknown concept type: {ref.type}")

    def sample_rows(
        self, ref: ConceptRef, n: int = 5
    ) -> list[dict[str, Any]] | None:
        if ref.type != TABLE_TYPE:
            return None
        sql = (
            f"SELECT * FROM {_quote_ident(ref.hint['schema'])}."
            f"{_quote_ident(ref.hint['table'])} LIMIT %s"
        )
        try:
            return self._query(sql, (int(n),))
        except Exception:
            return None
