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

import ipaddress
import re
import socket
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from markdownify import markdownify

_USER_AGENT = (
    "okf-reference-agent/0.1 "
    "(+https://github.com/open-knowledge-format/open-knowledge-format)"
)
_MAX_MARKDOWN_BYTES = 40 * 1024
# The raw HTML is truncated before conversion so that a huge page cannot
# exhaust memory inside `markdownify`.
_MAX_RAW_BYTES = 2 * 1024 * 1024
# A declared Content-Length larger than this is refused without reading.
_MAX_CONTENT_LENGTH = 5 * 1024 * 1024
_MAX_REDIRECTS = 3
_READ_CHUNK = 64 * 1024

_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
_HREF_RE = re.compile(r"""href\s*=\s*["']([^"'#\s]+)["']""", re.IGNORECASE)


class FetchError(Exception):
    pass


@dataclass(frozen=True)
class Page:
    url: str
    title: str | None
    markdown: str
    links: list[str]


def _extract_title(html: str) -> str | None:
    m = _TITLE_RE.search(html)
    if not m:
        return None
    raw = re.sub(r"\s+", " ", m.group(1)).strip()
    return raw or None


def _extract_links(html: str, base_url: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for match in _HREF_RE.finditer(html):
        href = match.group(1).strip()
        if not href:
            continue
        scheme = urlparse(href).scheme.lower()
        if scheme and scheme not in ("http", "https", ""):
            continue
        absolute, _ = urldefrag(urljoin(base_url, href))
        if absolute in seen:
            continue
        seen.add(absolute)
        out.append(absolute)
    return out


def _truncate(text: str, max_bytes: int) -> str:
    encoded = text.encode("utf-8", errors="replace")
    if len(encoded) <= max_bytes:
        return text
    return encoded[:max_bytes].decode("utf-8", errors="ignore") + "\n\n[...truncated...]"


def _resolve_addresses(host: str) -> list[str]:
    """Resolve a hostname to IP strings. Swappable in tests."""
    infos = socket.getaddrinfo(host, None)
    return [info[4][0] for info in infos]


_BLOCKED_REASON = {
    "loopback": "loopback address",
    "private": "private address",
    "link-local": "link-local address",
    "multicast": "multicast address",
    "reserved": "reserved address",
    "unspecified": "unspecified address",
}


def _check_url(url: str, *, allow_private: bool = False) -> None:
    """Validate a URL before it is fetched.

    Raises `FetchError` for a non-HTTP scheme, a missing host, or (unless
    `allow_private` is set) a host that resolves to a non-public address.

    Internal catalogs are a supported deployment, so callers that crawl a
    private network pass `allow_private=True`. The default is the safe one for
    public crawling, including the redirect targets of a public seed.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise FetchError(f"unsupported scheme: {parsed.scheme or '(none)'}")
    if not parsed.hostname:
        raise FetchError("missing host in URL")
    if allow_private:
        return
    try:
        addresses = _resolve_addresses(parsed.hostname)
    except OSError as e:
        raise FetchError(f"cannot resolve host {parsed.hostname!r}: {e}") from e
    for address in addresses:
        try:
            ip = ipaddress.ip_address(address)
        except ValueError:
            continue
        for attr, reason in _BLOCKED_REASON.items():
            if getattr(ip, f"is_{attr}", False):
                raise FetchError(
                    f"blocked {reason}: {parsed.hostname} -> {address} "
                    f"(pass allow_private=True for internal hosts)"
                )


class _PolicyRedirectHandler(HTTPRedirectHandler):
    """Follow redirects only while every hop passes the caller's policy."""

    def __init__(self, validate: Callable[[str], None], max_hops: int = _MAX_REDIRECTS) -> None:
        self._validate = validate
        self.max_hops = max_hops
        self._hops = 0
        super().__init__()

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # urllib's own limits (`max_repeats`, `max_redirections`) are not the
        # documented cap, so count hops here.
        self._hops += 1
        if self._hops > self.max_hops:
            raise FetchError(
                f"too many redirects: more than {self.max_hops} hop(s)"
            )
        self._validate(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def urlopen(req, *, timeout, validate=None, allow_private=False, max_hops=None):
    """Open a request with a redirect handler that enforces the policy.

    Kept as a module-level function so tests can substitute it, mirroring the
    `urllib.request.urlopen` it replaces.
    """
    def _hop(newurl: str) -> None:
        _check_url(newurl, allow_private=allow_private)
        if validate is not None:
            validate(newurl)

    handler = _PolicyRedirectHandler(
        _hop, max_hops=_MAX_REDIRECTS if max_hops is None else max_hops
    )
    # Proxy discovery would resolve and connect on our behalf, so a private
    # address would never reach `_check_url`. Disable it explicitly.
    return build_opener(ProxyHandler({}), handler).open(req, timeout=timeout)


def _read_bounded(resp) -> bytes:
    """Read a response body, refusing anything past `_MAX_CONTENT_LENGTH`."""
    declared = resp.headers.get("Content-Length")
    if declared is not None:
        try:
            if int(declared) > _MAX_CONTENT_LENGTH:
                raise FetchError(
                    f"response too large: Content-Length {declared} exceeds "
                    f"{_MAX_CONTENT_LENGTH}"
                )
        except ValueError:
            pass

    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = resp.read(_READ_CHUNK)
        if not chunk:
            break
        total += len(chunk)
        if total > _MAX_CONTENT_LENGTH:
            raise FetchError(f"response too large: exceeded {_MAX_CONTENT_LENGTH}")
        chunks.append(chunk)
    return b"".join(chunks)


def fetch_and_parse(
    url: str,
    *,
    timeout: float = 10.0,
    validate: Callable[[str], None] | None = None,
    allow_private: bool = False,
    max_redirects: int = _MAX_REDIRECTS,
) -> Page:
    """Fetch a page and return it as Markdown plus its outbound links.

    `validate` is called on the requested URL and on every redirect target. It
    should raise to reject a URL. This is what makes a host allow-list hold
    across redirects; a check on the initial URL alone is bypassable.

    `allow_private` permits hosts that resolve to private addresses, for
    crawling an internal knowledge catalog.
    """
    _check_url(url, allow_private=allow_private)
    if validate is not None:
        validate(url)

    def _hop(newurl: str) -> None:
        _check_url(newurl, allow_private=allow_private)
        if validate is not None:
            validate(newurl)

    req = Request(url, headers={"User-Agent": _USER_AGENT, "Accept": "text/html,*/*;q=0.5"})
    try:
        with urlopen(
            req,
            timeout=timeout,
            validate=validate,
            allow_private=allow_private,
            max_hops=max_redirects,
        ) as resp:
            content_type = resp.headers.get("Content-Type", "")
            final_url = resp.geturl() or url
            # Re-check the URL actually served, including a redirect that the
            # handler let through.
            _hop(final_url)
            body_bytes = _read_bounded(resp)
    except FetchError:
        raise
    except Exception as e:
        raise FetchError(str(e)) from e

    if "html" not in content_type.lower():
        raise FetchError(f"non-HTML content-type: {content_type or 'unknown'}")

    charset = "utf-8"
    if "charset=" in content_type.lower():
        charset = content_type.lower().split("charset=", 1)[1].split(";", 1)[0].strip() or "utf-8"
    try:
        html = body_bytes.decode(charset, errors="replace")
    except LookupError:
        html = body_bytes.decode("utf-8", errors="replace")

    # Bound the HTML before conversion: `markdownify` walks the whole tree.
    html = _truncate(html, _MAX_RAW_BYTES)

    title = _extract_title(html)
    links = _extract_links(html, final_url)
    markdown = markdownify(html, heading_style="ATX")
    markdown = _truncate(markdown, _MAX_MARKDOWN_BYTES)

    return Page(url=final_url, title=title, markdown=markdown, links=links)
