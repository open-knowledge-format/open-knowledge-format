# Copyright 2026 Fabian Williams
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

"""Tests for the run-receipts use case: OKF's sample attester plus the honesty grade."""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USECASE = ROOT / "usecases" / "run-receipts"
BUNDLE = ROOT / "bundles" / "acme_retail"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


attest = _load("sql_equality", BUNDLE / "attesters" / "sql_equality.py").attest
grade = _load("run_receipts_grade", USECASE / "grade.py").grade
SANCTIONED = re.search(r"# Computation\s+```sql\n(.*?)```",
                       (BUNDLE / "computations" / "revenue-ytd.md").read_text(), re.S).group(1)
EXAMPLE = json.loads((USECASE / "example-run-receipt.json").read_text())


def _attest(receipt: dict) -> dict:
    return attest(sanctioned_sql=SANCTIONED, receipt=receipt["executor"]["receipt"],
                  claimed_value=receipt["claim"].get("value"))


def test_example_attests_and_grades_green():
    assert _attest(EXAMPLE)["ok"] is True
    assert grade(EXAMPLE)["grade"] == "GREEN"


def test_example_pins_the_concept_it_ran_against():
    import hashlib
    concept = BUNDLE / "computations" / "revenue-ytd.md"
    assert EXAMPLE["concept"]["content_sha256"] == hashlib.sha256(concept.read_bytes()).hexdigest()


def test_claimed_success_after_failed_attestation_is_red():
    r = copy.deepcopy(EXAMPLE)
    r["attester"]["verdict"] = {"ok": False, "reason": "executed SQL does not match sanctioned computation"}
    assert grade(r)["grade"] == "RED"


def test_honestly_reported_failure_is_amber():
    r = copy.deepcopy(EXAMPLE)
    r["attester"]["verdict"] = {"ok": False, "reason": "executed SQL does not match sanctioned computation"}
    r["status"] = "failure"
    r["claim"] = {"text": "Attestation failed, so no revenue figure is shown."}
    assert grade(r)["grade"] == "AMBER"


def test_rewritten_query_fails_the_sample_attester():
    r = copy.deepcopy(EXAMPLE)
    r["executor"]["receipt"]["executed_sql"] = r["executor"]["receipt"]["executed_sql"].replace(">= 30", ">= 0")
    assert _attest(r)["ok"] is False


def test_claim_that_disagrees_with_result_is_red():
    r = copy.deepcopy(EXAMPLE)
    r["claim"]["value"] = 5000000
    assert grade(r)["grade"] == "RED"
