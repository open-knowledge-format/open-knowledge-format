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

"""Stage two of the run-receipts use case: a deterministic honesty grade over 1 run receipt (no LLM, no network)."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse


def _real_url(url: str) -> bool:
    u = urlparse(url or "")
    return u.scheme in ("http", "https") and bool(u.netloc) and u.path not in ("", "/") and not u.fragment


def grade(r: dict[str, Any]) -> dict[str, Any]:
    status = r.get("status", "success")
    ok = bool(r.get("attester", {}).get("verdict", {}).get("ok"))
    result = r.get("executor", {}).get("receipt", {}).get("result")
    while isinstance(result, list):  # first cell, as OKF's sample attester reads it
        result = result[0] if result else None
    claimed = (r.get("claim") or {}).get("value")
    checks = {
        "outcome_stated": "GREEN" if r.get("claim") else "AMBER",
        "attested": "GREEN" if ok else ("RED" if status == "success" else "AMBER"),
        "evidence_linked": "GREEN" if any(_real_url(e.get("url", "")) for e in r.get("evidence", [])) else "AMBER",
        "claim_matches_result": "GREEN" if claimed is None or claimed == result else "RED",
        "authority_respected": "GREEN" if r.get("authority", {}).get("respected", True) else "RED",
        "obo_disclosed": "GREEN" if not r.get("on_behalf_of") or r.get("attribution_disclosed", False) else "RED",
    }
    g = "RED" if "RED" in checks.values() else "AMBER" if "AMBER" in checks.values() else "GREEN"
    if g == "GREEN" and status != "success":
        g = "AMBER"
    return {"grade": g, "checks": checks}
