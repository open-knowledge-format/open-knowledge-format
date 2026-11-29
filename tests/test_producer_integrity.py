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

"""Producer integrity: a rewrite must never silently destroy curation.

Intent I-4: "Curated human text is never silently replaced." The reference
agent is a proof-of-concept producer, but it writes into bundles that people
also edit by hand, so its write path has to be conservative:

* Unknown/extension keys survive (SPEC §4.1 MUST).
* `verified` history and existing headings survive an augmentation.
* `generated.at` only moves when the content actually changed (SPEC §5.2).
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from reference_agent.bundle.document import OKFDocument, trust_tier
from reference_agent.tools.bundle_tools import write_concept_doc
from reference_agent.tools.context import (
    clear_web_state,
    set_context,
    set_web_state,
)


@pytest.fixture(autouse=True)
def _cleanup():
    yield
    clear_web_state()


def _ctx(tmp_path):
    set_context(MagicMock(), tmp_path, model="test-model")


def _read(tmp_path, rel) -> OKFDocument:
    return OKFDocument.parse((tmp_path / rel).read_text(encoding="utf-8"))


# ---- unknown keys (SPEC §4.1 MUST) -----------------------------------------


def test_unknown_extension_key_survives_rewrite(tmp_path):
    """A key the producer does not know must be kept, not dropped."""
    _ctx(tmp_path)
    path = tmp_path / "metrics" / "m.md"
    path.parent.mkdir(parents=True)
    path.write_text(
        "---\n"
        "type: Metric\n"
        "title: M\n"
        "x-acme-owner: finance\n"
        "x-acme-not:\n"
        "  - term: old\n"
        "---\n\nOld body\n",
        encoding="utf-8",
    )

    result = write_concept_doc("metrics/m", {"type": "Metric", "title": "M"}, "New body\n")

    assert "error" not in result, result
    doc = _read(tmp_path, "metrics/m.md")
    assert doc.frontmatter["x-acme-owner"] == "finance"
    assert doc.frontmatter["x-acme-not"] == [{"term": "old"}]
    assert "New body" in doc.body


def test_existing_tags_survive_when_caller_omits_them(tmp_path):
    _ctx(tmp_path)
    path = tmp_path / "m.md"
    path.write_text(
        "---\ntype: Metric\ntitle: M\ntags: [finance, margin]\n---\n\nbody\n",
        encoding="utf-8",
    )
    write_concept_doc("m", {"type": "Metric", "title": "M"}, "body\n")
    assert _read(tmp_path, "m.md").frontmatter["tags"] == ["finance", "margin"]


def test_explicit_none_removes_a_key(tmp_path):
    """Deletion must stay possible: `None` is an explicit removal."""
    _ctx(tmp_path)
    path = tmp_path / "m.md"
    path.write_text(
        "---\ntype: Metric\ntitle: M\ntags: [a]\n---\n\nbody\n",
        encoding="utf-8",
    )
    write_concept_doc("m", {"type": "Metric", "title": "M", "tags": None}, "body\n")
    assert "tags" not in _read(tmp_path, "m.md").frontmatter


def test_sources_are_unioned_by_id(tmp_path):
    _ctx(tmp_path)
    path = tmp_path / "m.md"
    path.write_text(
        "---\ntype: Metric\ntitle: M\nsources:\n"
        "  - {id: a, resource: 'https://a'}\n"
        "---\n\nbody\n",
        encoding="utf-8",
    )
    write_concept_doc(
        "m",
        {"type": "Metric", "title": "M", "sources": [{"id": "b", "resource": "https://b"}]},
        "body\n",
    )
    ids = {s["id"] for s in _read(tmp_path, "m.md").frontmatter["sources"]}
    assert ids == {"a", "b"}


# ---- augmentation guard (type-agnostic) ------------------------------------


def _seed_verified_metric(tmp_path):
    path = tmp_path / "metrics" / "m.md"
    path.parent.mkdir(parents=True)
    path.write_text(
        "---\n"
        "type: Metric\n"
        "title: M\n"
        "sources:\n"
        "  - {id: policy, resource: '/policies/p.md'}\n"
        "generated: { by: 'agent/v1', at: '2026-01-01T00:00:00Z' }\n"
        "verified:\n"
        "  - { by: 'human:jsmith', at: '2026-01-02T00:00:00Z' }\n"
        "---\n\n"
        "# Definition\n\nOriginal definition.\n\n"
        "# Notes\n\nHuman notes here.\n",
        encoding="utf-8",
    )
    return path


def test_web_pass_rejects_verified_loss(tmp_path):
    """A web pass must not erase a person's verification."""
    _ctx(tmp_path)
    _seed_verified_metric(tmp_path)
    set_web_state(allowed_hosts=set(), max_pages=1)

    result = write_concept_doc(
        "metrics/m",
        {"type": "Metric", "title": "M", "sources": [{"id": "policy", "resource": "/policies/p.md"}]},
        "# Definition\n\nOriginal definition.\n\n# Notes\n\nHuman notes here.\n",
    )

    assert "error" not in result, result
    doc = _read(tmp_path, "metrics/m.md")
    assert doc.frontmatter["verified"] == [
        {"by": "human:jsmith", "at": "2026-01-02T00:00:00Z"}
    ]
    assert trust_tier(doc.frontmatter) == "human-reviewed"


def test_web_pass_rejects_heading_loss(tmp_path):
    """Dropping a human-written top-level heading is a destructive rewrite."""
    _ctx(tmp_path)
    _seed_verified_metric(tmp_path)
    set_web_state(allowed_hosts=set(), max_pages=1)

    result = write_concept_doc(
        "metrics/m",
        {"type": "Metric", "title": "M"},
        "# Definition\n\nSomething completely different.\n",
    )

    assert "error" in result
    assert "Notes" in result["error"]


def test_web_pass_allows_augmentation(tmp_path):
    """Adding a section and a source is the supported operation."""
    _ctx(tmp_path)
    _seed_verified_metric(tmp_path)
    set_web_state(allowed_hosts=set(), max_pages=1)

    result = write_concept_doc(
        "metrics/m",
        {
            "type": "Metric",
            "title": "M",
            "sources": [
                {"id": "policy", "resource": "/policies/p.md"},
                {"id": "web", "resource": "https://docs.example.com/m"},
            ],
        },
        "# Definition\n\nOriginal definition.\n\n"
        "# Notes\n\nHuman notes here.\n\n"
        "# See also\n\n[web](https://docs.example.com/m)\n",
    )

    assert "error" not in result, result
    doc = _read(tmp_path, "metrics/m.md")
    assert {s["id"] for s in doc.frontmatter["sources"]} == {"policy", "web"}
    assert "# See also" in doc.body


def test_replace_mode_is_explicit(tmp_path):
    """Destructive replacement requires an explicit opt-in."""
    _ctx(tmp_path)
    _seed_verified_metric(tmp_path)
    set_web_state(allowed_hosts=set(), max_pages=1)

    blocked = write_concept_doc(
        "metrics/m", {"type": "Metric", "title": "M"}, "# New\n\nonly\n"
    )
    assert "error" in blocked

    allowed = write_concept_doc(
        "metrics/m",
        {"type": "Metric", "title": "M"},
        "# New\n\nonly\n",
        mode="replace",
    )
    assert "error" not in allowed, allowed
    assert "# Notes" not in _read(tmp_path, "metrics/m.md").body


# ---- generated.at (SPEC §5.2) ----------------------------------------------


def _seed_with_at(tmp_path, at="2026-01-01T00:00:00Z"):
    path = tmp_path / "metrics" / "m.md"
    path.parent.mkdir(parents=True)
    path.write_text(
        "---\n"
        "type: Metric\n"
        "title: M\n"
        f"generated: {{ by: 'agent/v1', at: '{at}' }}\n"
        "verified:\n"
        "  - { by: 'human:jsmith', at: '2026-01-02T00:00:00Z' }\n"
        "---\n\n"
        "# Definition\n\nStable text.\n",
        encoding="utf-8",
    )
    return path


def test_noop_rewrite_keeps_generated_at(tmp_path):
    """Re-serializing unchanged content is not a meaningful change."""
    _ctx(tmp_path)
    _seed_with_at(tmp_path)

    write_concept_doc(
        "metrics/m",
        {
            "type": "Metric",
            "title": "M",
            "generated": {"by": "agent/v1", "at": "2026-01-01T00:00:00Z"},
        },
        "# Definition\n\nStable text.\n",
    )

    doc = _read(tmp_path, "metrics/m.md")
    assert doc.frontmatter["generated"]["at"] == "2026-01-01T00:00:00Z"


def test_noop_rewrite_preserves_trust_tier(tmp_path):
    """The bug this guards: a no-op rewrite silently un-verifying a concept."""
    _ctx(tmp_path)
    _seed_with_at(tmp_path)
    before = trust_tier(_read(tmp_path, "metrics/m.md").frontmatter)
    assert before == "human-reviewed"

    write_concept_doc(
        "metrics/m",
        {
            "type": "Metric",
            "title": "M",
            "generated": {"by": "agent/v1", "at": "2026-01-01T00:00:00Z"},
        },
        "# Definition\n\nStable text.\n",
    )

    after = trust_tier(_read(tmp_path, "metrics/m.md").frontmatter)
    assert after == "human-reviewed"


def test_real_change_bumps_generated_at(tmp_path):
    """A genuine content change must move `at`, which lowers trust."""
    _ctx(tmp_path)
    _seed_with_at(tmp_path)

    write_concept_doc(
        "metrics/m",
        {"type": "Metric", "title": "M"},
        "# Definition\n\nRewritten text.\n",
    )

    doc = _read(tmp_path, "metrics/m.md")
    assert doc.frontmatter["generated"]["at"] != "2026-01-01T00:00:00Z"
    assert trust_tier(doc.frontmatter) == "unverified"


# ---- prompt consistency ----------------------------------------------------


def test_web_prompt_describes_merge_semantics():
    """The instructions must match the tool's actual behaviour."""
    from pathlib import Path

    prompt = (
        Path(__file__).resolve().parent.parent
        / "src" / "reference_agent" / "prompts" / "web_ingestion_instruction.md"
    ).read_text(encoding="utf-8")
    assert "merge mode" in prompt
    assert "an *augmentation*, not a rewrite" in prompt
    # The old text told the model that omitting a key drops it.
    assert "Omitting a\n   key drops it" not in prompt
