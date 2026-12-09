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

"""Medium and low findings from the review, other than the blocking ones."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
SCAN = REPO / "skills" / "okf-consume" / "scripts" / "scan.py"
VALIDATE = REPO / "skills" / "okf-generate" / "scripts" / "validate.py"
BUNDLES = REPO / "bundles"

sys.path.insert(0, str(REPO / "src"))


# ---- M1: .inf / .nan actually construct --------------------------------


@pytest.mark.parametrize("scalar", [".inf", ".Inf", ".INF", "+.inf"])
def test_reference_agent_constructs_positive_infinity(scalar):
    from reference_agent.bundle.document import OKFDocument

    doc = OKFDocument.parse(f"---\ntype: X\nv: {scalar}\n---\n\nbody\n")
    assert doc.frontmatter["v"] == math.inf


@pytest.mark.parametrize("scalar", ["-.inf", "-.Inf"])
def test_reference_agent_constructs_negative_infinity(scalar):
    from reference_agent.bundle.document import OKFDocument

    doc = OKFDocument.parse(f"---\ntype: X\nv: {scalar}\n---\n\nbody\n")
    assert doc.frontmatter["v"] == -math.inf


@pytest.mark.parametrize("scalar", [".nan", ".NaN", ".NAN"])
def test_reference_agent_constructs_nan(scalar):
    from reference_agent.bundle.document import OKFDocument

    doc = OKFDocument.parse(f"---\ntype: X\nv: {scalar}\n---\n\nbody\n")
    assert math.isnan(doc.frontmatter["v"])


def test_scan_constructs_infinity(tmp_path):
    """The duplicate copy in the scripts must agree."""
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        "---\ntype: Metric\ntags: [.inf, '-.inf', .nan]\n---\n\nbody\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    tags = json.loads(result.stdout)["concepts"][0]["tags"]
    # Tag values are stringified, but they must not raise and must round-trip.
    assert tags == ["inf", "-.inf", "nan"]


# ---- M2: `_walk_concepts` parses each file once ------------------------


def test_walk_concepts_parses_each_file_once(tmp_path):
    from reference_agent.viewer import generator

    bundle = tmp_path / "b"
    (bundle / "tables").mkdir(parents=True)
    for i in range(3):
        (bundle / "tables" / f"t{i}.md").write_text(
            f"---\ntype: BigQuery Table\ntitle: T{i}\n---\n\nbody {i}\n",
            encoding="utf-8",
        )

    calls = {"n": 0}
    real = generator.OKFDocument.parse

    def counting(text):
        calls["n"] += 1
        return real(text)

    generator.OKFDocument.parse = staticmethod(counting)
    try:
        concepts = generator._walk_concepts(bundle)
    finally:
        generator.OKFDocument.parse = staticmethod(real)

    assert len(concepts) == 3
    assert calls["n"] == 3, f"parsed {calls['n']} times for 3 files"


# ---- M4: no leftover resolver table in document.py --------------------

def test_document_module_has_no_unused_resolver_table():
    from reference_agent.bundle import document

    assert not hasattr(document, "_RESOLVERS_WITHOUT_TIMESTAMP"), (
        "the loader-era resolver table is dead; the dumper uses its own"
    )


# ---- M5: CI must not depend on the platform's line endings ------------


def test_repo_pins_line_endings_for_ci():
    """Windows `core.autocrlf` would make the `git diff` gates noisy."""
    attributes = REPO / ".gitattributes"
    assert attributes.is_file(), "missing .gitattributes"
    text = attributes.read_text(encoding="utf-8")
    assert "text=auto" in text
    assert "eol=lf" in text


def test_ci_does_not_run_git_diff_without_pinning_autocrlf():
    ci = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    if "git diff" in ci:
        assert "autocrlf" in ci or ".gitattributes" in ci


# ---- eyeball the shipped bundles after the .gitattributes change ------


@pytest.mark.parametrize("name", ["acme_retail", "ga4", "crypto_bitcoin", "stackoverflow"])
def test_shipped_bundle_indexes_stay_lf(tmp_path, name):
    """The committed blobs must be LF, so the CI diff gate is stable.

    The working tree can legitimately hold CRLF on Windows (`core.autocrlf`).
    What matters is what git stores, which is what `.gitattributes` pins.
    """
    import shutil

    target = tmp_path / name
    shutil.copytree(BUNDLES / name, target)
    for path in target.rglob("*.md"):
        blob = subprocess.run(
            ["git", "show", f"HEAD:bundles/{name}/{path.relative_to(target).as_posix()}"],
            cwd=str(REPO), capture_output=True, check=False,
        )
        assert blob.returncode == 0, blob.stderr
        assert b"\r\n" not in blob.stdout, f"{path.name} is stored with CRLF"
