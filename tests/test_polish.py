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

"""Polish items: link extraction, lazy imports, CLI, docs, packaging."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(REPO / "src"))


# ---- F14: link extraction follows SPEC §6.1 --------------------------------


def test_links_in_code_fences_are_ignored(tmp_path):
    from reference_agent.viewer.generator import _extract_links

    body = (
        "```\n[not a link](x.md)\n```\n\n"
        "    [indented](y.md)\n\n"
        "Inline `[code](z.md)` is not a link.\n\n"
        "A [real link](r.md).\n"
    )
    assert _extract_links(body, tmp_path, tmp_path) == ["r"]


def test_reference_style_link_becomes_an_edge(tmp_path):
    """SPEC §6.1 counts reference-style links as links."""
    from reference_agent.viewer.generator import _extract_links

    body = (
        "See [the metric][m] and [the policy][p].\n\n"
        "[m]: ../metrics/revenue.md\n"
        "[p]: /policies/margin.md\n"
    )
    links = _extract_links(body, tmp_path / "tables", tmp_path)
    assert set(links) == {"metrics/revenue", "policies/margin"}


# ---- F15: `visualize` works without ADK ------------------------------------


def test_cli_imports_without_google_adk():
    """`visualize` must not require the agent dependencies."""
    import os

    code = (
        "import sys\n"
        "sys.modules['google.adk'] = None\n"
        "sys.modules['google.adk.runners'] = None\n"
        "sys.modules['google.adk.sessions'] = None\n"
        "sys.modules['google.adk.tools'] = None\n"
        "import reference_agent.cli\n"
        "print('ok')\n"
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO / "src")
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    assert "ok" in result.stdout


# ---- F19: parser strictness (SPEC §4) --------------------------------------


def test_delimiter_must_be_exactly_three_dashes():
    """§4: the file starts with a line that is exactly `---`."""
    from reference_agent.bundle.document import OKFDocument

    # Leading whitespace means this is not a frontmatter block at all, so the
    # whole file is the body and there is no `type`.
    doc = OKFDocument.parse("  ---\ntype: X\n---\n\nbody\n")
    assert doc.frontmatter == {}


def test_duplicate_keys_are_rejected():
    """§4: producers MUST NOT write duplicate keys; consumers MAY reject."""
    from reference_agent.bundle.document import OKFDocument, OKFDocumentError

    with pytest.raises(OKFDocumentError):
        OKFDocument.parse("---\ntype: X\ntitle: a\ntitle: b\n---\n\nbody\n")


# ---- F18: the BigQuery label convention matches BigQuery's rules ----------


def test_bq_label_value_is_sanitized():
    """BigQuery label values allow only [a-z0-9_-] and at most 63 chars."""
    from reference_agent.bundle.paths import bq_label_value

    value = bq_label_value("computations/revenue-ytd.md")
    assert re.fullmatch(r"[a-z0-9_-]{1,63}", value)
    # A long path is truncated, not rejected.
    assert len(bq_label_value("tables/" + "x" * 200)) <= 63


def test_run_on_bq_skill_documents_a_valid_label():
    text = (
        REPO / "bundles" / "acme_retail" / "skills" / "run-on-bq.md"
    ).read_text(encoding="utf-8")
    assert "63" in text or "sanitize" in text.lower()


# ---- F21 / F22: docs and metadata -----------------------------------------


def test_user_agent_points_at_the_org_repo():
    from reference_agent.web import fetcher

    assert "open-knowledge-format/open-knowledge-format" in fetcher._USER_AGENT
    assert "amirhormati" not in fetcher._USER_AGENT


def test_readme_does_not_pin_python_3_13():
    text = (REPO / "README.md").read_text(encoding="utf-8")
    assert "python3.13 -m venv" not in text


# ---- F20: CI config exists and covers the matrix --------------------------


def test_ci_workflow_exists():
    path = REPO / ".github" / "workflows" / "ci.yml"
    assert path.is_file(), "missing .github/workflows/ci.yml"
    text = path.read_text(encoding="utf-8")
    for version in ("3.11", "3.12", "3.13"):
        assert version in text
    assert "pytest" in text
    assert "validate.py" in text


def test_ci_actions_are_pinned_to_commit_shas():
    """The org enforces zizmor's `unpinned-uses` check.

    A tag like `actions/checkout@v4` is mutable: retargeting it would run
    different code with this repository's token. Pin the commit SHA and name
    the release in a comment.
    """
    import re

    text = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    uses = re.findall(r"^\s*-?\s*uses:\s*(\S+)", text, re.MULTILINE)
    assert uses, "no `uses:` entries found"
    for ref in uses:
        _, _, version = ref.partition("@")
        assert re.fullmatch(r"[0-9a-f]{40}", version), (
            f"{ref} is not pinned to a 40-character commit SHA"
        )


def test_ci_declares_workflow_level_permissions():
    """zizmor's `excessive-permissions` wants a workflow-level block."""
    import yaml

    data = yaml.safe_load((REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    assert data.get("permissions") == {"contents": "read"}
