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

"""Trust and freshness must agree across every consumer (SPEC §5.2, §5.3, §5.5).

The reference agent and `scan.py` are two independent consumers. A concept
that one calls human-reviewed and the other calls unverified is a defect
regardless of which one is right, and the dangerous direction is a
malformed timestamp *inflating* trust.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCAN = REPO / "skills" / "okf-consume" / "scripts" / "scan.py"

sys.path.insert(0, str(REPO / "src"))

from reference_agent.bundle.document import OKFDocument, is_stale, trust_tier  # noqa: E402


def _agent(frontmatter_yaml: str) -> dict:
    return OKFDocument.parse(f"---\n{frontmatter_yaml}\n---\n\nbody\n").frontmatter


def _scan(tmp_path: Path, frontmatter_yaml: str) -> dict:
    root = tmp_path / "bundle"
    root.mkdir(parents=True, exist_ok=True)
    (root / "x.md").write_text(
        f"---\ntype: Metric\n{frontmatter_yaml}\n---\n\nbody\n", encoding="utf-8"
    )
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["concepts"][0]


# ---- malformed verified.at (SPEC §5.2: ignore the event) -------------------


def test_malformed_verified_at_without_generated_is_unverified():
    """No `generated` must not make a garbage timestamp current."""
    fm = _agent('verified:\n  - { by: "human:x", at: "soon" }')
    assert trust_tier(fm) == "unverified"


def test_malformed_verified_at_without_generated_agrees_in_scan(tmp_path):
    concept = _scan(tmp_path, 'verified:\n  - { by: "human:x", at: "soon" }')
    assert concept["trust"] == "unverified"


def test_valid_event_without_generated_is_still_current():
    """The absence of `generated` is legitimate and must keep working."""
    fm = _agent('verified:\n  - { by: "human:x", at: "2026-01-01T00:00:00Z" }')
    assert trust_tier(fm) == "human-reviewed"


# ---- malformed generated.at ------------------------------------------------


def test_malformed_generated_at_is_unverified():
    fm = _agent(
        'generated: { by: "a/b", at: "not-a-date" }\n'
        'verified:\n  - { by: "human:x", at: "2026-01-02T00:00:00Z" }'
    )
    assert trust_tier(fm) == "unverified"


def test_malformed_generated_at_agrees_in_scan(tmp_path):
    concept = _scan(
        tmp_path,
        'generated: { by: "a/b", at: "not-a-date" }\n'
        'verified:\n  - { by: "human:x", at: "2026-01-02T00:00:00Z" }',
    )
    assert concept["trust"] == "unverified"


def test_trust_parity_across_cases(tmp_path):
    """Every case must produce the same tier in both consumers."""
    cases = [
        # (frontmatter, expected)
        ('generated: { by: "a/b", at: "2026-01-01T00:00:00Z" }\n'
         'verified:\n  - { by: "human:x", at: "2026-01-02T00:00:00Z" }', "human-reviewed"),
        ('generated: { by: "a/b", at: "2026-01-01T00:00:00Z" }\n'
         'verified:\n  - { by: "human:x", at: "2025-01-02T00:00:00Z" }', "unverified"),
        ('verified:\n  - { by: "team:finance", at: "2026-01-02T00:00:00Z" }', "machine-confirmed"),
        ('verified:\n  - { by: "human:", at: "2026-01-02T00:00:00Z" }', "unverified"),
        ('verified:\n  - { by: "human:x" }', "unverified"),
        ('verified: []', "unverified"),
        ('type: Metric', "unverified"),
    ]
    for index, (fm_text, expected) in enumerate(cases):
        agent_tier = trust_tier(_agent(fm_text))
        scan_tier = _scan(tmp_path / str(index), fm_text)["trust"]
        assert agent_tier == expected, f"agent case {index}: {agent_tier!r} != {expected!r}"
        assert scan_tier == expected, f"scan case {index}: {scan_tier!r} != {expected!r}"


# ---- blank semantics for stale_after (SPEC §11.2) --------------------------


NOW = datetime(2026, 6, 1, tzinfo=timezone.utc)


def test_empty_list_stale_after_is_not_stale():
    """§11.2: an empty list is the same as an absent key."""
    assert is_stale({"stale_after": []}, now=NOW) is False


def test_empty_list_stale_after_agrees_in_scan(tmp_path):
    concept = _scan(tmp_path, "stale_after: []")
    assert concept["stale"] is False


@pytest.mark.parametrize("raw", ["{}", "0", "false"])
def test_non_empty_malformed_stale_after_is_stale(raw, tmp_path):
    """A value that is present but unparseable is never fresh (§5.5)."""
    assert is_stale({"stale_after": _agent(f"stale_after: {raw}")["stale_after"]}, now=NOW) is True
    assert _scan(tmp_path, f"stale_after: {raw}")["stale"] is True
