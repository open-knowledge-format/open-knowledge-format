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
"""Tests for the JSON Schemas in schema/ and the conformance suite in conformance/."""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "schema"
CONFORMANCE = REPO / "conformance"
BUNDLES = REPO / "bundles"
SCAN = REPO / "skills" / "okf-consume" / "scripts" / "scan.py"
RESERVED = ("index.md", "log.md")


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _jsonable(value):
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_jsonable(v) for v in value]
    return value


def _frontmatter(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    head, _, _ = text[4:].partition("\n---\n")
    meta = yaml.safe_load(head)
    return _jsonable(meta) if isinstance(meta, dict) else None


def _concepts(bundle: Path) -> list[Path]:
    found = []
    for path in sorted(bundle.rglob("*.md")):
        if path.name in RESERVED:
            continue
        meta = _frontmatter(path)
        if meta and meta.get("type"):
            found.append(path)
    return found


CONCEPT_SCHEMA = _load(SCHEMA / "okf-concept.schema.json")
INDEX_SCHEMA = _load(SCHEMA / "okf-bundle-index.schema.json")
CONCEPT_VALIDATOR = Draft202012Validator(CONCEPT_SCHEMA)
INDEX_VALIDATOR = Draft202012Validator(INDEX_SCHEMA)
BUNDLE_DIRS = sorted(p for p in BUNDLES.iterdir() if p.is_dir())
GEN = {"by": "reference_agent/x", "at": "2026-06-01T00:00:00Z"}


@pytest.mark.parametrize("schema", [CONCEPT_SCHEMA, INDEX_SCHEMA], ids=["concept", "index"])
def test_schemas_are_valid_json_schema(schema):
    Draft202012Validator.check_schema(schema)


@pytest.mark.parametrize("bundle", BUNDLE_DIRS, ids=lambda p: p.name)
def test_shipped_concepts_match_the_concept_schema(bundle: Path):
    concepts = _concepts(bundle)
    assert concepts
    for path in concepts:
        errors = [e.message for e in CONCEPT_VALIDATOR.iter_errors(_frontmatter(path))]
        assert not errors, f"{path.relative_to(REPO)}: {errors}"


@pytest.mark.parametrize("bundle", BUNDLE_DIRS, ids=lambda p: p.name)
def test_shipped_root_index_matches_the_index_schema(bundle: Path):
    meta = _frontmatter(bundle / "index.md")
    if meta is not None:
        assert not list(INDEX_VALIDATOR.iter_errors(meta))


def test_minimal_concept_is_valid():
    assert not list(CONCEPT_VALIDATOR.iter_errors({"type": "Metric"}))


def test_unknown_keys_and_unknown_status_are_valid():
    meta = {"type": "Metric", "x-acme-owner": "finance", "status": "retired", "generated": {"by": "x", "extra": 1}}
    assert not list(CONCEPT_VALIDATOR.iter_errors(meta))


def test_single_verified_mapping_and_single_source_are_valid():
    meta = {
        "type": "Metric",
        "verified": {"by": "human:a", "at": "2026-06-02"},
        "sources": {"resource": "all queries in project X"},
    }
    assert not list(CONCEPT_VALIDATOR.iter_errors(meta))


INVALID = {
    "missing-type": {"title": "x"},
    "blank-type": {"type": "  "},
    "type-not-a-string": {"type": 3},
    "tags-not-a-list": {"type": "M", "tags": "a, b"},
    "generated-without-by": {"type": "M", "generated": {"at": "2026-06-01T00:00:00Z"}},
    "datetime-without-offset": {"type": "M", "generated": {"by": "x", "at": "2026-06-30T10:00"}},
    "verified-without-at": {"type": "M", "verified": [{"by": "human:a"}]},
    "verified-without-by": {"type": "M", "verified": [{"at": "2026-06-01"}]},
    "stale-after-not-a-timestamp": {"type": "M", "stale_after": "next tuesday"},
    "source-without-resource": {"type": "M", "sources": [{"id": "a"}]},
    "negative-usage-count": {"type": "M", "sources": [{"resource": "r", "usage_count": -1}]},
    "parameter-without-type": {"type": "M", "parameters": [{"name": "year"}]},
    "parameter-required-not-boolean": {"type": "M", "parameters": [{"name": "y", "type": "integer", "required": "yes"}]},
    "computation-without-runtime": {"type": "Attested Computation"},
    "receipt-not-a-list": {"type": "M", "executor": {"resource": "r", "receipt": "job_id"}},
}


@pytest.mark.parametrize("name", sorted(INVALID))
def test_concept_schema_rejects_malformed_frontmatter(name):
    assert list(CONCEPT_VALIDATOR.iter_errors(INVALID[name]))


def test_attested_computation_with_runtime_is_valid():
    meta = {
        "type": "Attested Computation",
        "runtime": "bigquery",
        "parameters": [{"name": "year", "type": "integer"}],
        "executor": {"resource": "/skills/run.md", "receipt": ["job_id"]},
        "attester": {"resource": "/attesters/check.py"},
        "generated": copy.deepcopy(GEN),
    }
    assert not list(CONCEPT_VALIDATOR.iter_errors(meta))


def test_bundle_index_schema_checks_version_shape():
    assert not list(INDEX_VALIDATOR.iter_errors({"okf_version": "0.3", "x-acme-owner": "a"}))
    assert list(INDEX_VALIDATOR.iter_errors({"okf_version": 0.3}))
    assert list(INDEX_VALIDATOR.iter_errors({"okf_version": "v3"}))


EXPECTED = _load(CONFORMANCE / "expected.json")


@pytest.fixture(scope="module")
def scan_result() -> dict:
    proc = subprocess.run(
        [sys.executable, str(SCAN), str(CONFORMANCE / "bundle"), "--now", EXPECTED["now"], "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_conformance_bundle_declares_the_expected_version(scan_result):
    assert scan_result["okf_version"] == EXPECTED["okf_version"]


def test_conformance_bundle_has_exactly_the_expected_concepts(scan_result):
    assert {c["id"] for c in scan_result["concepts"]} == set(EXPECTED["concepts"])
    assert sorted(n["path"] for n in scan_result["not_concepts"]) == EXPECTED["not_concepts"]


@pytest.mark.parametrize("concept_id", sorted(EXPECTED["concepts"]))
def test_consumer_matches_expected_results(scan_result, concept_id):
    actual = next(c for c in scan_result["concepts"] if c["id"] == concept_id)
    for key, value in EXPECTED["concepts"][concept_id].items():
        assert actual[key] == value, f"{concept_id}: {key}"


def test_conformance_expectations_cover_every_tier_and_outcome():
    results = EXPECTED["concepts"].values()
    assert {r["trust"] for r in results} == {"unverified", "machine-confirmed", "human-reviewed"}
    assert {r["stale"] for r in results} == {True, False}
    assert {r["current"] for r in results} == {True, False}


def _body_digest(document: str) -> str:
    text = document.replace("\r\n", "\n")
    _, _, body = text[4:].partition("\n---\n")
    return "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()


DIGESTS = _load(CONFORMANCE / "digest.json")


@pytest.mark.parametrize("case", DIGESTS["documents"], ids=lambda c: c["name"])
def test_body_digest_vectors(case):
    assert _body_digest(case["document"]) == case["body_digest"]


def test_body_digest_ignores_frontmatter_and_line_endings_but_not_content():
    by_name = {c["name"]: c["body_digest"] for c in DIGESTS["documents"]}
    assert by_name["plain"] == by_name["same-body-other-frontmatter"] == by_name["crlf"]
    assert by_name["plain"] != by_name["changed-body"]
    assert len(set(by_name.values())) == len(by_name) - 2


@pytest.mark.parametrize("case", DIGESTS["assets"], ids=lambda c: c["name"])
def test_asset_digest_vectors(case):
    digest = "sha256:" + hashlib.sha256(case["content"].encode("utf-8")).hexdigest()
    assert digest == case["digest"]
