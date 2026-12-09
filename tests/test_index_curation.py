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

"""Index regeneration must add, not overwrite (intent I-4, I-6).

`regenerate_indexes` runs automatically at the end of every enrichment. On a
hand-curated bundle it must be a no-op for existing prose: the README calls
`bundles/acme_retail` hand-written, and its directory descriptions are the
curation, not generated filler.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from reference_agent.bundle.index import regenerate_indexes

REPO = Path(__file__).resolve().parent.parent
BUNDLES = REPO / "bundles"


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _concept(typ: str, title: str, desc: str = "") -> str:
    d = f"description: {desc}\n" if desc else ""
    return f"---\ntype: {typ}\ntitle: {title}\n{d}---\n\nBody\n"


# ---- curation preservation -------------------------------------------------


def test_curated_description_survives_regeneration(tmp_path):
    """A hand-written index entry keeps its prose."""
    root = tmp_path / "bundle"
    _write(root, "metrics/m.md", _concept("Metric", "Revenue"))
    _write(
        root,
        "index.md",
        '---\nokf_version: "0.3"\ntitle: T\n---\n\n# Subdirectories\n\n'
        "* [metrics](metrics/index.md) - Hand-written: the money numbers.\n",
    )

    regenerate_indexes(root, synthesize=lambda *a, **k: "SYNTHESIZED")

    text = (root / "index.md").read_text(encoding="utf-8")
    assert "Hand-written: the money numbers." in text
    assert "SYNTHESIZED" not in text


def test_new_directory_gets_a_description(tmp_path):
    """New content is still discoverable: the feature keeps working."""
    root = tmp_path / "bundle"
    _write(root, "index.md", '---\nokf_version: "0.3"\n---\n\n')
    _write(root, "metrics/m.md", _concept("Metric", "Revenue", "Revenue by day."))

    regenerate_indexes(root, synthesize=lambda *a, **k: "synthesized text")

    text = (root / "index.md").read_text(encoding="utf-8")
    assert "metrics/index.md" in text


def test_existing_entry_is_not_duplicated(tmp_path):
    root = tmp_path / "bundle"
    _write(root, "metrics/m.md", _concept("Metric", "Revenue", "Revenue by day."))
    _write(
        root,
        "index.md",
        '---\nokf_version: "0.3"\n---\n\n# Subdirectories\n\n'
        "* [metrics](metrics/index.md) - curated.\n",
    )

    regenerate_indexes(root, synthesize=lambda *a, **k: "x")

    text = (root / "index.md").read_text(encoding="utf-8")
    assert text.count("metrics/index.md") == 1
    assert "curated." in text


# ---- reserved files and dot paths (SPEC §3.1, §3.2) ------------------------


def test_log_md_is_not_an_index_entry(tmp_path):
    root = tmp_path / "bundle"
    _write(root, "index.md", '---\nokf_version: "0.3"\n---\n\n')
    _write(root, "log.md", "# Log\n\n## 2026-01-01\n* created\n")
    _write(root, "a.md", _concept("Metric", "A"))

    regenerate_indexes(root, synthesize=lambda *a, **k: "x")

    text = (root / "index.md").read_text(encoding="utf-8")
    assert "log.md" not in text


def test_dot_directory_is_not_indexed(tmp_path):
    root = tmp_path / "bundle"
    _write(root, "index.md", '---\nokf_version: "0.3"\n---\n\n')
    _write(root, ".github/GUIDE.md", _concept("Reference", "Guide"))
    _write(root, "a.md", _concept("Metric", "A"))

    regenerate_indexes(root, synthesize=lambda *a, **k: "x")

    assert not (root / ".github" / "index.md").exists()
    assert ".github" not in (root / "index.md").read_text(encoding="utf-8")


def test_file_without_type_is_not_an_entry(tmp_path):
    root = tmp_path / "bundle"
    _write(root, "index.md", '---\nokf_version: "0.3"\n---\n\n')
    _write(root, "README.md", "# Readme\n\nNot a concept.\n")
    _write(root, "NOTES.md", "---\ntitle: Notes\n---\n\nNo type.\n")
    _write(root, "a.md", _concept("Metric", "A"))

    regenerate_indexes(root, synthesize=lambda *a, **k: "x")

    text = (root / "index.md").read_text(encoding="utf-8")
    assert "README.md" not in text
    assert "NOTES.md" not in text
    assert "a.md" in text


def test_asset_only_directory_gets_a_description(tmp_path):
    """`attesters/` holds only code; the parent index must still describe it."""
    root = tmp_path / "bundle"
    _write(root, "index.md", '---\nokf_version: "0.3"\n---\n\n')
    _write(root, "attesters/check.py", "print('hi')\n")
    _write(root, "attesters/index.md", "# Attester\n\n* [check.py](check.py) - Checks things.\n")

    regenerate_indexes(root, synthesize=lambda *a, **k: "Checker code.")

    text = (root / "index.md").read_text(encoding="utf-8")
    assert "attesters/index.md" in text


# ---- the shipped, hand-curated bundles (intent I-6) ------------------------


@pytest.mark.parametrize("name", ["acme_retail", "ga4", "crypto_bitcoin", "stackoverflow"])
def test_shipped_bundle_index_is_stable(tmp_path, name):
    """Regenerating a shipped bundle never loses or rewrites its curation.

    Regeneration may *add* a missing entry (for example `attesters/` in the
    acme bundle) and may drop the reserved `log.md`. It must not replace a
    hand-written description, and it must be idempotent.
    """
    import shutil

    from reference_agent.bundle.index import _existing_entries

    src = BUNDLES / name
    root = tmp_path / name
    shutil.copytree(src, root)

    before_text = (root / "index.md").read_text(encoding="utf-8")
    curated = {
        target: (title, desc)
        for target, (title, desc) in _existing_entries(root / "index.md").items()
        if desc and target != "log.md"
    }

    regenerate_indexes(root, synthesize=lambda *a, **k: "SYNTHESIZED DESCRIPTION")
    after_text = (root / "index.md").read_text(encoding="utf-8")

    assert "SYNTHESIZED" not in after_text
    after_entries = _existing_entries(root / "index.md")
    for target, (title, desc) in curated.items():
        assert after_entries.get(target) == (title, desc), (
            f"{name}: curated entry for {target} was lost or rewritten"
        )

    # Idempotent: a second run changes nothing.
    regenerate_indexes(root, synthesize=lambda *a, **k: "SYNTHESIZED DESCRIPTION")
    assert (root / "index.md").read_text(encoding="utf-8") == after_text
    assert (root / "index.md").read_text(encoding="utf-8") != ""
