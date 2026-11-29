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

"""SPEC §4 requires the YAML 1.2 core schema, not PyYAML's 1.1 default.

The three loaders (reference agent, scanner, validator) are independent by
design — the scripts must run without the package importable — so they are
pinned to the same fixture here rather than refactored into a shared module.

The trap this guards: "drop the 1.1 resolvers" is not the same as "implement
1.2". Dropping `int`/`bool` wholesale turns `usage_count: 1240` into a string
and still leaves `010` as octal. Only the 1.1 *extras* may go.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
VALIDATE = REPO / "skills" / "okf-generate" / "scripts" / "validate.py"
SCAN = REPO / "skills" / "okf-consume" / "scripts" / "scan.py"

# (yaml scalar, expected Python value per the 1.2 core schema)
CASES = [
    # 1.2 core keeps real booleans, ints, floats, null.
    ("true", True),
    ("false", False),
    ("True", True),
    ("1240", 1240),
    ("-7", -7),
    ("0x1f", 31),
    ("0o17", 15),
    ("1.5", 1.5),
    ("null", None),
    ("~", None),
    # 1.1-only forms must stay as written.
    ("on", "on"),
    ("off", "off"),
    ("yes", "yes"),
    ("no", "no"),
    ("y", "y"),
    ("n", "n"),
    ("010", "010"),
    ("1_000", "1_000"),
    ("12:30", "12:30"),
]


def _load_with_reference_agent():
    sys.path.insert(0, str(REPO / "src"))
    from reference_agent.bundle.document import OKFDocument

    def load(scalar: str):
        doc = OKFDocument.parse(f"---\ntype: X\nvalue: {scalar}\n---\n\nbody\n")
        return doc.frontmatter["value"]

    return load


def _scan_value(goal: str, tmp_path: Path):
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        f"---\ntype: Metric\nvalue: {goal}\n---\n\nbody\n", encoding="utf-8"
    )
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["concepts"][0]


@pytest.mark.parametrize("scalar,expected", CASES)
def test_reference_agent_loader_is_yaml12(scalar, expected):
    load = _load_with_reference_agent()
    assert load(scalar) == expected


@pytest.mark.parametrize(
    "scalar,expected",
    [
        ("1240", 1240),
        ("1.5", 1.5),
        ("on", "on"),
        ("no", "no"),
        ("010", "010"),
        ("1_000", "1_000"),
        ("12:30", "12:30"),
    ],
)
def test_scanner_loader_is_yaml12(scalar, expected, tmp_path):
    """`scan.py` normalizes through `as_tags`, so read the raw value via grep."""
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        f"---\ntype: Metric\ntags: [{scalar}]\n---\n\nbody\n", encoding="utf-8"
    )
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    tags = json.loads(result.stdout)["concepts"][0]["tags"]
    assert tags == [str(expected)]


def test_scanner_does_not_split_a_scalar_tag(tmp_path):
    """§11.2: a scalar `tags` value is one tag, never split at commas."""
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        "---\ntype: Metric\ntags: sales, orders\n---\n\nbody\n", encoding="utf-8"
    )
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True, text=True, check=False,
    )
    tags = json.loads(result.stdout)["concepts"][0]["tags"]
    assert tags == ["sales, orders"]


def test_type_no_is_still_a_concept(tmp_path):
    """`type: no` is the string "no" under 1.2, not the boolean False."""
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text("---\ntype: no\ntitle: X\n---\n\nbody\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True, text=True, check=False,
    )
    concepts = json.loads(result.stdout)["concepts"]
    assert len(concepts) == 1
    assert concepts[0]["type"] == "no"


def test_validator_accepts_type_no(tmp_path):
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text("---\ntype: no\ntitle: X\n---\n\nbody\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(VALIDATE), str(root)], capture_output=True, text=True, check=False
    )
    assert "not a concept" not in result.stdout


def test_validator_flags_bool_in_a_list(tmp_path):
    """A boolean hidden inside `tags` must be reported, not silently kept."""
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        "---\ntype: Metric\ntitle: X\ntags: [ok, true]\n---\n\nbody\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(VALIDATE), str(root)], capture_output=True, text=True, check=False
    )
    assert "W117" in result.stdout
