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
from collections import defaultdict
from pathlib import Path
from typing import Callable

from reference_agent.bundle.document import OKFDocument
from reference_agent.bundle.synthesizer import synthesize_description

_INDEX_FILE = "index.md"
_LOG_FILE = "log.md"
_FALLBACK_MODEL = "gemini-flash-latest"
_OKF_VERSION = "0.3"

# `* [Title](target) - description`
_ENTRY_RE = re.compile(r"^\s*[*-]\s+\[(?P<title>[^\]]*)\]\((?P<target>[^)]*)\)\s*(?:-\s*(?P<desc>.*))?$")


def _skip_path(relative: Path) -> bool:
    """SPEC §3.2: files and directories whose names start with `.` are not
    part of the bundle."""
    return any(part.startswith(".") for part in relative.parts)


def _load_doc(path: Path) -> OKFDocument | None:
    try:
        return OKFDocument.parse(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _existing_entries(index_path: Path) -> dict[str, tuple[str, str]]:
    """Map each existing index target to its (title, description).

    Preserving these is what keeps `regenerate_indexes` from overwriting hand
    written prose. A curator may deliberately use a shorter title in the index
    than in the concept frontmatter, so the title is preserved too.
    """
    if not index_path.exists():
        return {}
    entries: dict[str, tuple[str, str]] = {}
    for line in index_path.read_text(encoding="utf-8").splitlines():
        m = _ENTRY_RE.match(line)
        if not m:
            continue
        target = m.group("target").strip()
        title = (m.group("title") or "").strip()
        desc = (m.group("desc") or "").strip()
        if target and target not in entries:
            entries[target] = (title, desc)
    return entries


def _existing_order(index_path: Path) -> list[str]:
    """Targets in the order the index already lists them."""
    if not index_path.exists():
        return []
    order: list[str] = []
    for line in index_path.read_text(encoding="utf-8").splitlines():
        m = _ENTRY_RE.match(line)
        if m and m.group("target").strip():
            order.append(m.group("target").strip())
    return order


def _build_index_text(
    entries: list[tuple[str, str, str, str]],
    curated: dict[str, tuple[str, str]] | None = None,
    order: list[str] | None = None,
) -> str:
    # entries: (type, title, relative_link, description)
    curated = curated or {}
    order = order or []
    rank = {link: i for i, link in enumerate(order)}

    grouped: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for typ, title, link, desc in entries:
        # A curated title or description wins over the concept's frontmatter.
        if link in curated:
            curated_title, curated_desc = curated[link]
            if curated_title:
                title = curated_title
            # An empty curated description still protects the text from being
            # replaced by a generated one.
            desc = curated_desc
        grouped[typ or "Other"].append((title, link, desc))

    sections: list[str] = []
    for typ in sorted(grouped):
        lines = [f"# {typ}", ""]
        # Keep the author's order for entries that are already listed; put new
        # entries after them, alphabetically. Reordering a curated index is a
        # needless diff and makes the operation non-idempotent.
        rows = sorted(
            grouped[typ],
            key=lambda e: (rank.get(e[1], len(rank)), e[0].lower()),
        )
        for title, link, desc in rows:
            suffix = f" - {desc}" if desc else ""
            lines.append(f"* [{title}]({link}){suffix}")
        sections.append("\n".join(lines))
    return "\n\n".join(sections) + "\n"


def _root_frontmatter(index_path: Path) -> str:
    """The frontmatter block for the bundle-root `index.md` (OKF v0.3 §8.1).

    An existing block is kept verbatim, so that a regeneration does not drop
    or re-serialize the bundle metadata. A new bundle gets `okf_version`.
    """
    if index_path.exists():
        lines = index_path.read_text(encoding="utf-8").removeprefix("\ufeff").splitlines()
        if lines and lines[0].strip() == "---":
            for i in range(1, len(lines)):
                if lines[i].strip() == "---":
                    return "\n".join(lines[: i + 1]) + "\n\n"
    return f'---\nokf_version: "{_OKF_VERSION}"\n---\n\n'


def _directories_to_index(bundle_root: Path) -> list[Path]:
    dirs: set[Path] = set()
    for md in bundle_root.rglob("*.md"):
        relative = md.relative_to(bundle_root)
        if _skip_path(relative):
            continue
        cur = md.parent
        while cur != bundle_root.parent:
            dirs.add(cur)
            if cur == bundle_root:
                break
            cur = cur.parent
    return sorted(dirs)


def regenerate_indexes(
    bundle_root: Path,
    *,
    model: str = _FALLBACK_MODEL,
    synthesize: Callable[..., str] = synthesize_description,
) -> list[Path]:
    """Regenerate `index.md` files, preserving existing curation.

    The generator adds entries for new concepts and directories. It keeps any
    description that already exists in an index file, and never rewrites an
    entry that is already present. This makes the operation safe to run over a
    hand-curated bundle, which the enrich command does automatically.
    """
    bundle_root = Path(bundle_root)
    written: list[Path] = []
    if not bundle_root.exists():
        return written

    directories = sorted(
        _directories_to_index(bundle_root),
        key=lambda p: (-len(p.relative_to(bundle_root).parts), str(p)),
    )

    dir_descriptions: dict[Path, str] = {}

    for directory in directories:
        entries: list[tuple[str, str, str, str]] = []

        for child in sorted(directory.iterdir()):
            if child.name == _INDEX_FILE:
                continue
            if child.is_file() and child.suffix == ".md":
                # SPEC §3.1: `log.md` is reserved and is never a concept.
                if child.name == _LOG_FILE:
                    continue
                doc = _load_doc(child)
                if doc is None:
                    continue
                fm = doc.frontmatter
                # SPEC §3.2: a `.md` file without a non-empty `type` is not a
                # concept, so it does not get an index entry.
                if not fm.get("type"):
                    continue
                title = str(fm.get("title") or child.stem)
                desc = str(fm.get("description") or "")
                typ = str(fm.get("type") or "")
                entries.append((typ, title, child.name, desc))
            elif child.is_dir():
                if child.name.startswith("."):
                    continue
                desc = dir_descriptions.get(child, "")
                entries.append(("Subdirectories", child.name, f"{child.name}/{_INDEX_FILE}", desc))

        if not entries:
            continue

        index_path = directory / _INDEX_FILE
        curated = _existing_entries(index_path)
        order = _existing_order(index_path)
        text = _build_index_text(entries, curated, order)
        if directory == bundle_root:
            text = _root_frontmatter(index_path) + text

        previous = index_path.read_text(encoding="utf-8") if index_path.exists() else None
        if previous != text:
            index_path.write_text(text, encoding="utf-8")
            written.append(index_path)

        if directory == bundle_root:
            continue

        # A directory that already has a curated description keeps it; only a
        # directory with no description needs a synthesized one.
        target = f"{directory.relative_to(bundle_root).as_posix()}/{_INDEX_FILE}"
        if target in curated and curated[target][1]:
            dir_descriptions[directory] = curated[target][1]
            continue
        if directory in dir_descriptions:
            continue

        pairs = [(title, desc) for _, title, _, desc in entries]
        if len(pairs) == 1 and pairs[0][1]:
            dir_descriptions[directory] = pairs[0][1]
        else:
            rel = str(directory.relative_to(bundle_root))
            dir_descriptions[directory] = synthesize(rel, pairs, model=model)

    return written
