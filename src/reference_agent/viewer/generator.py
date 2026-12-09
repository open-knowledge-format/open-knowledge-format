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

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from reference_agent.bundle.document import (
    OKFDocument,
    OKFDocumentError,
    is_stale,
    normalize_verified,
    trust_tier,
)

_INDEX_NAME = "index.md"
_LOG_NAME = "log.md"
_LINK_RE = re.compile(r"\]\(([^)\s]+\.md)(?:#[A-Za-z0-9_\-]*)?\)")
# `[text][label]` (reference style) and the `[label]: target` definition.
_REF_USE_RE = re.compile(r"\[[^\]]*\]\[([^\]]+)\]")
_REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*<?([^\s>]+)>?", re.MULTILINE)
_FENCE_RE = re.compile(r"^(```|~~~)")


def _prose_text(body: str) -> str:
    """Body text outside fenced, indented, and inline code.

    §6.1: only real links count. A `[x](y.md)` inside a code sample is not a
    link, and treating it as one invents edges.
    """
    lines: list[str] = []
    fence: str | None = None
    for line in body.splitlines():
        stripped = line.lstrip()
        if fence is None and _FENCE_RE.match(stripped):
            fence = stripped[:3]
            continue
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        if line.startswith(("    ", "\t")):
            continue
        lines.append(re.sub(r"`[^`]*`", "", line))
    return "\n".join(lines)
_TYPE_PALETTE = {
    "BigQuery Dataset": "#8b5cf6",
    "BigQuery Table": "#3b82f6",
    "Reference": "#10b981",
}
_DEFAULT_NODE_COLOR = "#94a3b8"


@dataclass
class Concept:
    id: str
    type: str
    title: str
    description: str
    resource: str
    tags: list[str]
    body: str
    status: str = "stable"
    generated: dict[str, Any] = field(default_factory=dict)
    verified: list[dict[str, Any]] = field(default_factory=list)
    stale_after: str = ""
    sources: list[dict[str, Any]] = field(default_factory=list)
    trust_tier: str = "unverified"
    stale: bool = False
    links_to: list[str] = field(default_factory=list)

    def to_node(self) -> dict[str, Any]:
        color = _TYPE_PALETTE.get(self.type, _DEFAULT_NODE_COLOR)
        return {
            "data": {
                "id": self.id,
                "label": self.title or self.id,
                "type": self.type,
                "description": self.description,
                "resource": self.resource,
                "tags": self.tags,
                "status": self.status,
                "generated": self.generated,
                "verified": self.verified,
                "stale_after": self.stale_after,
                "sources": self.sources,
                "trust_tier": self.trust_tier,
                "stale": self.stale,
                "color": color,
                "size": 30 + min(60, len(self.body) // 200),
            }
        }


def _extract_links(body: str, doc_dir: Path, bundle_root: Path) -> list[str]:
    """Concept ids that the body links to (OKF v0.3 §6.1).

    Only inline links and reference-style links count. Links inside code are
    not links. A target that starts with `/` resolves from the bundle root;
    other targets resolve from the directory of the linking file.
    """
    text = _prose_text(body)
    targets = [m.group(1) for m in _LINK_RE.finditer(text)]

    # Reference-style links: set the targets from the definition list, then
    # add the target of every `[text][label]` use.
    definitions = {label: target for label, target in _REF_DEF_RE.findall(text)}
    for label in _REF_USE_RE.findall(text):
        target = definitions.get(label)
        if target:
            targets.append(target)

    out: list[str] = []
    seen: set[str] = set()
    bundle_root_resolved = bundle_root.resolve()
    for raw in targets:
        target = unquote(raw)
        if "://" in target or target.startswith("#"):
            continue
        base = bundle_root if target.startswith("/") else doc_dir
        try:
            resolved = (base / target.lstrip("/")).resolve().relative_to(bundle_root_resolved)
        except ValueError:
            continue
        rel = resolved.as_posix()
        if rel.endswith(".md"):
            rel = rel[:-3]
        if rel and rel not in seen:
            seen.add(rel)
            out.append(rel)
    return out


def _walk_concepts(bundle_root: Path) -> list[Concept]:
    concepts: list[Concept] = []
    for md_path in sorted(bundle_root.rglob("*.md")):
        relative = md_path.relative_to(bundle_root)
        # SPEC §3.2: dot-paths are not part of the bundle.
        if any(part.startswith(".") for part in relative.parts):
            continue
        # Reserved files are not concepts (OKF v0.3 §3.1).
        if md_path.name in (_INDEX_NAME, _LOG_NAME):
            continue
        try:
            doc = OKFDocument.parse(md_path.read_text(encoding="utf-8"))
        except OKFDocumentError:
            continue
        fm = doc.frontmatter or {}
        # SPEC §3.2: a `.md` file without a non-empty `type` is not a concept.
        if not fm.get("type"):
            continue
        rel = md_path.relative_to(bundle_root).with_suffix("")
        concept_id = "/".join(rel.parts)
        tags = fm.get("tags") or []
        if not isinstance(tags, list):
            tags = [str(tags)]
        generated = fm.get("generated") if isinstance(fm.get("generated"), dict) else {}
        sources = fm.get("sources")
        if isinstance(sources, dict):
            sources = [sources]
        elif not isinstance(sources, list):
            sources = []
        concept = Concept(
            id=concept_id,
            type=str(fm.get("type") or "Unknown"),
            title=str(fm.get("title") or concept_id),
            description=str(fm.get("description") or ""),
            resource=str(fm.get("resource") or ""),
            tags=[str(t) for t in tags],
            body=doc.body or "",
            status=str(fm.get("status") or "stable"),
            generated=generated or {},
            verified=normalize_verified(fm),
            stale_after=str(fm.get("stale_after") or ""),
            sources=[s for s in sources if isinstance(s, dict)],
            trust_tier=trust_tier(fm),
            stale=is_stale(fm),
            links_to=_extract_links(doc.body or "", md_path.parent, bundle_root),
        )
        concepts.append(concept)
    return concepts


def _build_graph(concepts: list[Concept]) -> dict[str, Any]:
    ids = {c.id for c in concepts}
    nodes = [c.to_node() for c in concepts]
    edges: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str]] = set()
    for c in concepts:
        for target in c.links_to:
            if target == c.id or target not in ids:
                continue
            key = (c.id, target)
            if key in seen_edges:
                continue
            seen_edges.add(key)
            edges.append({
                "data": {
                    "id": f"{c.id}__{target}",
                    "source": c.id,
                    "target": target,
                }
            })
    bodies = {c.id: c.body for c in concepts}
    types = sorted({c.type for c in concepts})
    return {
        "nodes": nodes,
        "edges": edges,
        "bodies": bodies,
        "types": types,
        "palette": _TYPE_PALETTE,
    }


def _load_template() -> str:
    template_path = Path(__file__).parent / "templates" / "viz.html"
    return template_path.read_text(encoding="utf-8")


def _load_asset(name: str) -> str:
    asset_path = Path(__file__).parent / "static" / name
    return asset_path.read_text(encoding="utf-8")


def _json_island(value: Any) -> str:
    """Serialize a value for an inert `<script type="application/json">` island.

    `json.dumps` alone is not safe inside a `<script>` element: a value that
    contains the literal `</script>` would terminate the element early and let
    the rest of the payload run as markup. Escaping `<`, `>` and `&` (plus the
    two JavaScript line separators) keeps the payload inert while still
    parsing back to the identical value with `JSON.parse`.
    """
    text = json.dumps(value, default=str, ensure_ascii=False)
    return (
        text.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _inline_script(asset: str, name: str) -> str:
    """Return JavaScript text that is safe to inline inside `<script>`.

    A `</script` sequence anywhere in the asset would end the element early.
    The vendored bundles are pinned and contain none; fail loudly if a future
    upgrade introduces one, rather than silently emitting broken HTML.
    """
    if "</script" in asset.lower():
        raise ValueError(
            f"vendored asset {name!r} contains '</script' and cannot be inlined"
        )
    return asset


def generate_visualization(
    bundle_root: Path,
    out_path: Path,
    *,
    bundle_name: str | None = None,
) -> dict[str, int]:
    """Walk a bundle and write a single self-contained HTML visualization.

    Returns counts: {'concepts': N, 'edges': M, 'bytes': K}.
    """
    bundle_root = Path(bundle_root)
    out_path = Path(out_path)
    if not bundle_root.is_dir():
        raise FileNotFoundError(f"Bundle directory not found: {bundle_root}")

    concepts = _walk_concepts(bundle_root)
    graph = _build_graph(concepts)
    template = _load_template()
    name = bundle_name or bundle_root.resolve().name

    html = (
        template
        .replace("/*__VIZ_CSS__*/", _load_asset("viz.css"))
        .replace(
            "/*__CYTOSCAPE_JS__*/",
            _inline_script(_load_asset("cytoscape.min.js"), "cytoscape.min.js"),
        )
        .replace(
            "/*__MARKED_JS__*/",
            _inline_script(_load_asset("marked.min.js"), "marked.min.js"),
        )
        .replace(
            "/*__PURIFY_JS__*/",
            _inline_script(_load_asset("purify.min.js"), "purify.min.js"),
        )
        .replace("/*__VIZ_JS__*/", _inline_script(_load_asset("viz.js"), "viz.js"))
        .replace("__BUNDLE_NAME__", _json_island(name))
        .replace("__BUNDLE_DATA__", _json_island(graph))
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")

    return {
        "concepts": len(concepts),
        "edges": len(graph["edges"]),
        "bytes": len(html.encode("utf-8")),
    }
