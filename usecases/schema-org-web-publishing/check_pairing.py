#!/usr/bin/env python3
"""Check that the sample page and the sample OKF bundle describe each other.

Offline: reads page.html and sample-bundle/ next to this file. The page's live
URLs map to the local files through BUNDLE_BASE. Checks both directions:

page -> bundle
  1. The page's rel="alternate" type="text/markdown" link resolves to a concept.
  2. That concept's `resource` is the page's canonical URL, which is also the
     JSON-LD BlogPosting's @id and url.
bundle -> page
  3. Every @id in the concept's `entities` list is a node in the page's graph.
  4. The summary's `sources` entry `id: article` resolves to the full text, and
     the full text has the same `resource`.
  5. The worked place carries the Wikidata item the guide names.

Also prints each document's trust tier from its own current `verified` events
(SPEC.md section 5.3). Needs PyYAML. Exit status 0 when every check passes.

Usage:
    python check_pairing.py
"""
from __future__ import annotations

import json
import posixpath
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
BUNDLE = HERE / "sample-bundle"
BUNDLE_BASE = "https://travelmemo.com/okf/"
PLACE = "https://travelmemo.com/ontology/places/saint-tropez"
WIKIDATA = "https://www.wikidata.org/wiki/Q1813"


class Head(HTMLParser):
    """Collects the canonical link, the Markdown alternate and JSON-LD blocks."""

    def __init__(self) -> None:
        super().__init__()
        self.canonical = self.markdown = None
        self.jsonld: list[str] = []
        self._in_jsonld = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        elif tag == "link" and a.get("rel") == "alternate" and a.get("type") == "text/markdown":
            self.markdown = a.get("href")
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld = True
            self.jsonld.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_jsonld = False

    def handle_data(self, data):
        if self._in_jsonld:
            self.jsonld[-1] += data


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    return yaml.safe_load(text.split("\n---\n", 1)[0].removeprefix("---\n")) or {}


def when(value) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def tier(meta: dict) -> str:
    """Trust tier from current verified events only (section 5.3)."""
    generated = meta.get("generated") or {}
    since = when(generated["at"]) if generated.get("at") else None
    current = [v for v in meta.get("verified") or [] if since is None or when(v["at"]) >= since]
    if any(str(v.get("by", "")).startswith("human:") for v in current):
        return "human-reviewed"
    return "machine-confirmed" if current else "unverified"


def main() -> int:
    failures: list[str] = []

    def check(label: str, ok: bool, detail: str = "") -> None:
        print(f"  {'ok  ' if ok else 'FAIL'} {label}" + (f": {detail}" if detail and not ok else ""))
        if not ok:
            failures.append(label)

    head = Head()
    head.feed((HERE / "page.html").read_text(encoding="utf-8"))
    graph = [n for block in head.jsonld for n in json.loads(block).get("@graph", [])]
    nodes = {n["@id"]: n for n in graph if "@id" in n}
    posting = next(n for n in graph if n.get("@type") == "BlogPosting")

    print("page -> bundle")
    md = head.markdown or ""
    summary_path = BUNDLE / md.removeprefix(BUNDLE_BASE)
    check("Markdown alternate resolves to a concept", md.startswith(BUNDLE_BASE) and summary_path.is_file(), md)
    summary = frontmatter(summary_path)
    check("resource = canonical URL", summary.get("resource") == head.canonical,
          f"{summary.get('resource')} != {head.canonical}")
    check("resource = BlogPosting @id and url",
          summary.get("resource") == posting.get("@id") == posting.get("url"))

    print("bundle -> page")
    missing = [e for e in summary.get("entities") or [] if e not in nodes]
    check(f"all {len(summary.get('entities') or [])} entities are JSON-LD nodes", not missing, ", ".join(missing))
    article = next((s for s in summary.get("sources") or [] if s.get("id") == "article"), {})
    rel = posixpath.normpath(posixpath.join(summary_path.parent.relative_to(BUNDLE).as_posix(),
                                            article.get("resource", "")))
    full_path = BUNDLE / rel
    check("summary source 'article' resolves to the full text", bool(article) and full_path.is_file(), rel)
    full = frontmatter(full_path) if full_path.is_file() else {}
    check("full text has the same resource", full.get("resource") == summary.get("resource"))
    place = nodes.get(PLACE, {})
    check(f"{PLACE.rsplit('/', 1)[-1]} sameAs {WIKIDATA.rsplit('/', 1)[-1]}",
          PLACE in (summary.get("entities") or []) and WIKIDATA in (place.get("sameAs") or []))

    print("trust (per document)")
    print(f"  summary:   {tier(summary)}")
    print(f"  full text: {tier(full)}")
    print("PASS" if not failures else f"FAIL: {len(failures)} check(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
