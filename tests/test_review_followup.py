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

"""Regressions found by the code review of the remediation branch.

Each of these failed on the branch before the fix:

* C1 — an HTTP/SOCKS proxy bypasses the hostname-level private-IP check.
* C2 — a signed octal/hex scalar (`-0o17`) crashes both skill scripts.
* H1 — a `#`-leading line inside a fenced block counts as a heading.
* H2 — an unparseable existing file is treated as absent and overwritten.
* H3 — `max_redirects` was accepted but never enforced.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

REPO = Path(__file__).resolve().parent.parent
SCAN = REPO / "skills" / "okf-consume" / "scripts" / "scan.py"
VALIDATE = REPO / "skills" / "okf-generate" / "scripts" / "validate.py"

sys.path.insert(0, str(REPO / "src"))


# ---- C2: signed octal / hex must not crash --------------------------------


@pytest.mark.parametrize("scalar,expected", [
    ("-0o17", -15),
    ("+0o17", 15),
    ("-0x1f", -31),
    ("+0x1f", 31),
    ("0o17", 15),
    ("0x1f", 31),
])
def test_reference_agent_accepts_signed_prefixed_ints(scalar, expected):
    from reference_agent.bundle.document import OKFDocument

    doc = OKFDocument.parse(f"---\ntype: X\nn: {scalar}\n---\n\nbody\n")
    assert doc.frontmatter["n"] == expected


@pytest.mark.parametrize("scalar", ["-0o17", "+0x1f", "-0x1f"])
def test_scan_survives_signed_prefixed_int(scalar, tmp_path):
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        f"---\ntype: Metric\nn: {scalar}\n---\n\nbody\n", encoding="utf-8"
    )
    result = subprocess.run(
        [sys.executable, str(SCAN), str(root), "--json"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["concepts"][0]["id"] == "x"


@pytest.mark.parametrize("scalar", ["-0o17", "+0x1f"])
def test_validate_survives_signed_prefixed_int(scalar, tmp_path):
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "x.md").write_text(
        f"---\ntype: Metric\ntitle: X\nn: {scalar}\n---\n\nbody\n", encoding="utf-8"
    )
    result = subprocess.run(
        [sys.executable, str(VALIDATE), str(root)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Traceback" not in result.stderr


# ---- H1: headings must ignore fenced code ---------------------------------


def test_heading_guard_ignores_fenced_code():
    from reference_agent.tools.bundle_tools import _heading_lines

    body = (
        "# Overview\n\n"
        "# Computation\n\n"
        "```sql\n"
        "# Compute revenue by day\n"
        "SELECT 1\n"
        "```\n"
    )
    assert _heading_lines(body) == ["# Overview", "# Computation"]


def test_heading_guard_accepts_sql_comment_change(tmp_path):
    """A web pass may rewrite a SQL comment without tripping the guard."""
    from reference_agent.tools.bundle_tools import write_concept_doc
    from reference_agent.tools.context import clear_web_state, set_context, set_web_state

    _ = tmp_path
    root = tmp_path / "bundle"
    (root / "computations").mkdir(parents=True)
    path = root / "computations" / "rev.md"
    path.write_text(
        "---\ntype: Attested Computation\ntitle: Rev\nruntime: bigquery\n---\n\n"
        "# Computation\n\n```sql\n# Compute revenue\nSELECT 1\n```\n",
        encoding="utf-8",
    )
    set_context(MagicMock(), root, model="m")
    set_web_state(allowed_hosts=set(), max_pages=1)
    try:
        result = write_concept_doc(
            "computations/rev",
            {"type": "Attested Computation", "title": "Rev", "runtime": "bigquery"},
            "# Computation\n\n```sql\n# Compute daily revenue\nSELECT 1\n```\n",
        )
    finally:
        clear_web_state()
    assert "error" not in result, result


# ---- H2: an unreadable existing file must not be overwritten -------------


def test_unparseable_existing_doc_is_not_overwritten(tmp_path):
    from reference_agent.tools.bundle_tools import write_concept_doc
    from reference_agent.tools.context import set_context

    root = tmp_path / "bundle"
    (root / "metrics").mkdir(parents=True)
    path = root / "metrics" / "m.md"
    original = (
        "---\ntype: Metric\ntitle: A\ntitle: B\nx-owner: finance\n---\n\n"
        "# Definition\n\nHuman text\n"
    )
    path.write_text(original, encoding="utf-8")
    set_context(MagicMock(), root, model="m")

    result = write_concept_doc(
        "metrics/m", {"type": "Metric", "title": "M"}, "new body\n"
    )

    assert "error" in result
    assert path.read_text(encoding="utf-8") == original


# ---- H3: the redirect cap is enforced ------------------------------------

def test_redirect_hop_cap_is_enforced():
    from reference_agent.web.fetcher import FetchError, _PolicyRedirectHandler

    seen: list[str] = []
    handler = _PolicyRedirectHandler(lambda url: seen.append(url), max_hops=2)
    req = MagicMock()
    req.get_method.return_value = "GET"
    req.full_url = "https://a.example.com/0"
    req.headers = {}

    # The hop counter must trip before urllib's own handling is reached, so a
    # chain longer than 2 is refused regardless of what `super()` would do.
    with pytest.raises(Exception) as exc:
        for i in range(1, 4):
            handler.redirect_request(
                req, None, 302, "Found", {}, f"https://a.example.com/{i}"
            )
    assert isinstance(exc.value, FetchError)
    assert "too many redirects" in str(exc.value)
    # The third hop was never validated, because the cap fires first.
    assert len(seen) == 2


def test_max_redirects_flows_into_the_handler():
    from reference_agent.web import fetcher

    captured = {}

    class _Opener:
        def open(self, req, timeout=None):
            return MagicMock()

    def fake_build(*handlers):
        captured["handlers"] = handlers
        return _Opener()

    with patch.object(fetcher, "build_opener", fake_build), patch.object(
        fetcher, "_read_bounded", return_value=b"<html></html>"
    ), patch.object(fetcher, "_check_url", lambda *a, **k: None):
        try:
            fetcher.fetch_and_parse(
                "https://e.example.com/", max_redirects=1, allow_private=True
            )
        except Exception:
            pass
    from reference_agent.web.fetcher import _PolicyRedirectHandler

    redirectors = [h for h in captured.get("handlers", []) if isinstance(h, _PolicyRedirectHandler)]
    assert redirectors, "no redirect handler installed"
    assert redirectors[0].max_hops == 1


# ---- C1: proxy discovery must not bypass the IP check --------------------


def test_opener_disables_proxy_discovery():
    """An environment proxy would resolve and connect on our behalf."""
    from reference_agent.web import fetcher

    handlers = []

    class _Opener:
        def open(self, req, timeout=None):
            raise RuntimeError("stop")

    def fake_build(*hs):
        handlers.extend(hs)
        return _Opener()

    with patch.object(fetcher, "build_opener", fake_build), patch.object(
        fetcher, "_check_url", lambda *a, **k: None
    ):
        with pytest.raises(fetcher.FetchError):
            fetcher.fetch_and_parse("https://e.example.com/", allow_private=True)

    from urllib.request import ProxyHandler

    proxies = [h for h in handlers if isinstance(h, ProxyHandler)]
    assert proxies, "no ProxyHandler installed"
    assert proxies[0].proxies == {}, "proxy discovery is still enabled"
