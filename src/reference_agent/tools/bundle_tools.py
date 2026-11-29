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

import re
from datetime import datetime, timezone
from typing import Any

from reference_agent.bundle.document import (
    REQUIRED_FRONTMATTER_KEYS,
    OKFDocument,
    OKFDocumentError,
)
from reference_agent.bundle.paths import concept_id_to_path, parse_concept_id
from reference_agent.tools.context import get_context, is_web_pass

_PREFERRED_KEY_ORDER = (
    "type",
    "resource",
    "title",
    "description",
    "tags",
    "status",
    "generated",
    "verified",
    "stale_after",
    "sources",
    "usage_window",
)

_FIELD_NAME_RE = re.compile(r"`([A-Za-z_][A-Za-z0-9_.]*)`")


def _section_content_lines(body: str, heading: str) -> list[str]:
    """Return non-blank lines under a top-level `# heading` section."""
    in_section = False
    out: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            in_section = stripped == heading
            continue
        if in_section and stripped:
            out.append(line)
    return out


def _schema_field_names(body: str) -> set[str]:
    names: set[str] = set()
    for line in _section_content_lines(body, "# Schema"):
        names.update(_FIELD_NAME_RE.findall(line))
    return names


def _sources_count(frontmatter: dict[str, Any]) -> int:
    sources = frontmatter.get("sources")
    if isinstance(sources, list):
        return len(sources)
    if sources:  # a bare mapping counts as one entry
        return 1
    return 0


def _reorder_frontmatter(fm: dict[str, Any]) -> dict[str, Any]:
    ordered: dict[str, Any] = {}
    for key in _PREFERRED_KEY_ORDER:
        if key in fm:
            ordered[key] = fm[key]
    for key, value in fm.items():
        if key not in ordered:
            ordered[key] = value
    return ordered


def read_existing_doc(concept_id: str) -> dict[str, Any] | None:
    """Return the existing OKF document for this concept, if one is already on
    disk.

    Use this before writing to refine prior content instead of overwriting
    blindly. Returns null when no document exists yet. When a document exists,
    returns {'frontmatter': <object>, 'body': <markdown string>}.
    """
    ctx = get_context()
    cid = parse_concept_id(concept_id)
    path = concept_id_to_path(ctx.bundle_root, cid)
    if not path.exists():
        return None
    doc = OKFDocument.parse(path.read_text(encoding="utf-8"))
    return {"frontmatter": doc.frontmatter, "body": doc.body}


_FENCE_RE = re.compile(r"^(```|~~~)")


def _prose_lines(body: str) -> list[str]:
    """Body lines outside fenced, indented, and inline code.

    A `#` at the start of a line inside a code block is a comment in that
    language, not a Markdown heading. Scanning it as a heading makes the
    augmentation guard reject a legitimate SQL-comment rewrite.
    """
    out: list[str] = []
    fence: str | None = None
    for line in (body or "").splitlines():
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
        out.append(re.sub(r"`[^`]*`", "", line))
    return out


def _heading_lines(body: str) -> list[str]:
    """Top-level `# heading` lines, in order, ignoring code.

    A rewrite that drops one of these removed a human-authored section.
    """
    out: list[str] = []
    for line in _prose_lines(body):
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("## "):
            out.append(stripped)
    return out


def _normalize_for_compare(fm: dict[str, Any], body: str) -> tuple[Any, str]:
    """A content fingerprint that ignores `generated` and formatting noise."""
    rest = {k: v for k, v in fm.items() if k != "generated"}
    return rest, (body or "").strip()


def _merge_frontmatter(
    existing: dict[str, Any] | None, incoming: dict[str, Any]
) -> dict[str, Any]:
    """Merge a new frontmatter into the existing one, preserving curation.

    SPEC §4.1: a producer that modifies a file MUST keep the keys it does not
    know. A caller that omits a key means "unchanged", not "delete"; an
    explicit `None` is an explicit removal.
    """
    if not existing:
        merged = {k: v for k, v in incoming.items() if v is not None}
        return merged

    merged = {k: v for k, v in existing.items() if k != "generated"}
    for key, value in incoming.items():
        if key == "generated":
            continue
        if value is None:
            merged.pop(key, None)
        elif key == "sources" and isinstance(value, list):
            merged[key] = _union_sources(existing.get("sources"), value)
        else:
            merged[key] = value
    return merged


def _union_sources(old: Any, new: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Union `sources` by `id`, keeping existing entries and their order."""
    merged: list[dict[str, Any]] = []
    seen: set[str] = set()
    for entry in _as_source_list(old) + new:
        key = str(entry.get("id") or entry.get("resource") or "")
        if key in seen:
            continue
        seen.add(key)
        merged.append(entry)
    return merged


def _as_source_list(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, dict)]
    return []


def _augmentation_error(
    existing: OKFDocument, incoming: dict[str, Any], new_body: str
) -> str | None:
    """Return an error message when a merge would destroy existing content.

    Any omitted key is *filled from the existing document* by
    `_merge_frontmatter`, so the only destructive cases left are the ones the
    caller actively changed.

    Two different authorities are in play, and they must not be conflated:

    * `verified` history and top-level headings are human authorship. No
      automated rewrite may erase them, whichever pass is running.
    * `# Schema` reflects the source metadata. The BigQuery pass is
      authoritative for it, so a column that was dropped upstream *should*
      disappear. Only the web pass, which reads untrusted pages, is refused.
    """
    old_fm = existing.frontmatter

    # `verified` is history: never let a rewrite erase an event.
    if "verified" in incoming and incoming["verified"] is not None:
        old_events = _as_source_list(old_fm.get("verified"))
        new_events = _as_source_list(incoming.get("verified"))
        if len(new_events) < len(old_events):
            return (
                f"Refusing to write: the existing `verified` history has "
                f"{len(old_events)} event(s) but your write supplies "
                f"{len(new_events)}. Omit `verified` to keep the history, or "
                f"pass every existing event plus any new one."
            )

    # Top-level headings are human-authored structure.
    old_headings = _heading_lines(existing.body)
    new_headings = _heading_lines(new_body)
    missing = [h for h in old_headings if h not in new_headings]
    if missing:
        shown = ", ".join(f"`{h}`" for h in missing[:8])
        return (
            f"Refusing to write: the existing document has top-level "
            f"heading(s) that your body drops: {shown}. Augment the existing "
            f"sections instead of replacing them, or pass mode='replace'."
        )

    # The BigQuery pass populates `# Schema` from real metadata and may
    # legitimately shrink it. The web pass may only augment it.
    if is_web_pass():
        old_fields = _schema_field_names(existing.body)
        if old_fields:
            gone = sorted(old_fields - _schema_field_names(new_body))
            if gone:
                shown = ", ".join(f"`{m}`" for m in gone[:10])
                truncated = " (and more)" if len(gone) > 10 else ""
                return (
                    f"Refusing to write: the existing # Schema section lists "
                    f"{len(old_fields)} field(s) populated from metadata, but "
                    f"your new # Schema is missing {len(gone)} of them: {shown}"
                    f"{truncated}. Add to the existing schema instead of "
                    f"replacing it."
                )
    return None


def _with_generated(
    fm: dict[str, Any], body: str, existing: OKFDocument | None, mode: str
) -> dict[str, Any]:
    """Fill in `generated`, preserving `at` when nothing meaningful changed.

    SPEC §5.2 defines `generated.at` as the time of the last *meaningful*
    change. Rewriting identical content must not move it, or a no-op rewrite
    would silently drop the concept's trust tier. Comparison is semantic, not
    byte-wise, because re-serialization is not byte-stable.
    """
    incoming_generated = fm.get("generated")
    generated = dict(incoming_generated) if isinstance(incoming_generated, dict) else {}

    caller_set_at = bool(generated.get("at"))
    if not generated.get("by"):
        ctx = get_context()
        generated["by"] = (
            f"reference_agent/{ctx.model}" if ctx.model else "reference_agent"
        )

    old_generated = {}
    unchanged = False
    if existing is not None and mode == "merge":
        old_generated = (
            existing.frontmatter.get("generated")
            if isinstance(existing.frontmatter.get("generated"), dict)
            else {}
        )
        old_rest, old_body = _normalize_for_compare(existing.frontmatter, existing.body)
        new_rest, new_body = _normalize_for_compare(fm, body)
        unchanged = old_rest == new_rest and old_body == new_body

    if caller_set_at:
        pass  # an explicit timestamp from the caller wins
    elif unchanged and old_generated.get("at"):
        generated["at"] = old_generated["at"]
    else:
        generated["at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    fm["generated"] = generated
    return fm


def write_concept_doc(
    concept_id: str,
    frontmatter: dict[str, Any],
    body: str,
    *,
    mode: str = "merge",
) -> dict[str, Any]:
    """Write an OKF markdown document for this concept.

    `frontmatter` must include at minimum `type` (OKF v0.3 §4.1). `title`,
    `description`, `resource`, and `tags` are strongly recommended when
    applicable. Provenance goes in the `sources` frontmatter family (not a
    `# Citations` body section); attribute individual body claims with markdown
    footnotes keyed to `sources[].id`. The `body` should contain the prose
    description plus `# Schema` and `# Common query patterns` sections.

    `mode="merge"` (the default) augments an existing document: unknown keys,
    existing `verified` history, existing top-level headings, and existing
    `sources` entries are preserved. `mode="replace"` overwrites the document
    and is reserved for deliberate authoring, not automated enrichment.

    Returns {'path': <relative path written>, 'bytes': <int>}.
    """
    if mode not in ("merge", "replace"):
        raise ValueError(f"mode must be 'merge' or 'replace', got {mode!r}")

    ctx = get_context()
    cid = parse_concept_id(concept_id)
    path = concept_id_to_path(ctx.bundle_root, cid)

    if ctx.allowed_concepts is not None and cid not in ctx.allowed_concepts:
        allowed = ", ".join("/".join(c) for c in sorted(ctx.allowed_concepts)) or "(none)"
        return {
            "error": (
                f"Refusing to write {concept_id!r}: it is outside the scope of "
                f"this run (allowed: {allowed}). The `--concept` filter limits "
                f"which concepts may be written; answer from the allowed "
                f"concepts or skip this page."
            ),
            "concept_id": concept_id,
        }

    existing: OKFDocument | None = None
    if path.exists():
        raw = path.read_text(encoding="utf-8")
        try:
            existing = OKFDocument.parse(raw)
        except Exception as e:  # noqa: BLE001 - any parse/decode failure
            if mode != "replace":
                # Treating an unreadable file as absent would switch off every
                # merge guard and let this write replace content it never saw.
                return {
                    "error": (
                        f"Refusing to write {concept_id!r}: the existing file "
                        f"cannot be parsed ({e}). Fix the file first, or pass "
                        f"mode='replace' to overwrite it deliberately."
                    ),
                    "concept_id": concept_id,
                }
            existing = None  # an explicit replace does not need the old doc

    incoming = dict(frontmatter)
    if mode == "merge" and existing is not None:
        guard_error = _augmentation_error(existing, incoming, body or "")
        if guard_error is not None:
            return {"error": guard_error, "concept_id": concept_id}
        fm = _merge_frontmatter(existing.frontmatter, incoming)
    else:
        fm = {k: v for k, v in incoming.items() if v is not None}

    fm = _with_generated(fm, body or "", existing, mode)
    fm = _reorder_frontmatter(fm)

    doc = OKFDocument(frontmatter=fm, body=body or "")
    try:
        doc.validate()
    except OKFDocumentError as e:
        return {
            "error": (
                f"Refusing to write document with invalid frontmatter: {e}. "
                f"Required keys: {', '.join(REQUIRED_FRONTMATTER_KEYS)}. "
                f"Re-call write_concept_doc with the complete frontmatter dict."
            ),
            "concept_id": concept_id,
        }

    # Keep the existing file's quoting of timestamps so that a rewrite does
    # not show quote-only diffs.
    if existing is not None:
        doc.plain_timestamps = existing.plain_timestamps
    elif path.exists():
        try:
            doc.plain_timestamps = OKFDocument.parse(
                path.read_text(encoding="utf-8")
            ).plain_timestamps
        except OKFDocumentError:
            pass

    path.parent.mkdir(parents=True, exist_ok=True)
    text = doc.serialize()
    path.write_text(text, encoding="utf-8")
    return {
        "path": str(path.relative_to(ctx.bundle_root)),
        "bytes": len(text.encode("utf-8")),
    }
