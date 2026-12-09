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

"""Redirect handling and resource bounds for the web fetcher (intent I-7).

A host allow-list checked only on the *requested* URL is not a control: an
allowed host can answer `302 Location: http://169.254.169.254/...` and the
default opener follows it. These tests pin the two properties the fetcher
must guarantee:

1. Every hop, including the final URL, satisfies the caller's policy.
2. A response cannot consume unbounded memory before truncation.
"""

from __future__ import annotations

import io
from unittest.mock import MagicMock, patch

import pytest

from reference_agent.web.fetcher import (
    FetchError,
    _check_url,
    fetch_and_parse,
)


def _response(
    body: bytes,
    *,
    content_type: str = "text/html; charset=utf-8",
    url: str = "https://example.com/page",
    content_length: int | None = None,
):
    """A response whose `read(n)` behaves like a real bounded stream."""
    resp = MagicMock()
    headers = {"Content-Type": content_type}
    if content_length is not None:
        headers["Content-Length"] = str(content_length)
    resp.headers = headers
    stream = io.BytesIO(body)
    resp.read.side_effect = lambda n=-1: stream.read(n)
    resp.geturl.return_value = url
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def _allow_only(host: str):
    def check(url: str) -> None:
        from urllib.parse import urlparse

        if urlparse(url).netloc != host:
            raise FetchError(f"host not allowed: {url}")

    return check


# ---- redirect policy --------------------------------------------------------


def test_redirect_to_disallowed_host_is_rejected():
    """The final URL must be re-checked, not just the requested one."""
    with patch("reference_agent.web.fetcher.urlopen") as urlopen:
        urlopen.return_value = _response(
            b"<html><body>secret</body></html>",
            url="https://evil.example.com/secret",
        )
        with pytest.raises(FetchError):
            fetch_and_parse(
                "https://docs.example.com/start",
                validate=_allow_only("docs.example.com"),
            )


def test_private_ip_target_is_rejected_by_default():
    """A host that resolves to a private address is not fetchable by default."""
    with patch("reference_agent.web.fetcher._resolve_addresses", return_value=["10.0.0.5"]):
        with pytest.raises(FetchError) as exc:
            _check_url("https://internal.example.com/x")
        assert "private" in str(exc.value).lower() or "blocked" in str(exc.value).lower()


def test_private_ip_allowed_with_opt_in():
    """Internal catalogs are a first-class target, so this must be opt-out."""
    with patch("reference_agent.web.fetcher._resolve_addresses", return_value=["10.0.0.5"]):
        _check_url("https://internal.example.com/x", allow_private=True)


def test_loopback_is_rejected_by_default():
    with patch("reference_agent.web.fetcher._resolve_addresses", return_value=["127.0.0.1"]):
        with pytest.raises(FetchError):
            _check_url("http://localhost:8000/x")


def test_public_address_is_allowed():
    with patch("reference_agent.web.fetcher._resolve_addresses", return_value=["93.184.216.34"]):
        _check_url("https://example.com/x")


# ---- response bounds --------------------------------------------------------


def test_oversized_content_length_is_rejected():
    with patch("reference_agent.web.fetcher.urlopen") as urlopen:
        urlopen.return_value = _response(
            b"", content_length=50 * 1024 * 1024
        )
        with pytest.raises(FetchError) as exc:
            fetch_and_parse("https://example.com/big")
        assert "too large" in str(exc.value).lower()


def test_chunked_read_stops_at_the_cap():
    """A body with no Content-Length must still be bounded."""
    from reference_agent.web import fetcher

    huge = b"<html><body>" + b"x" * (fetcher._MAX_CONTENT_LENGTH + 4096)
    with patch("reference_agent.web.fetcher.urlopen") as urlopen:
        urlopen.return_value = _response(huge)
        with pytest.raises(FetchError) as exc:
            fetch_and_parse("https://example.com/huge")
        assert "too large" in str(exc.value).lower()


def test_oversized_html_is_truncated_before_conversion():
    """Between the two bounds, the HTML is truncated, not refused."""
    from reference_agent.web import fetcher

    body = b"<html><head><title>big</title></head><body>" + (
        b"<p>" + b"x" * 4096 + b"</p>"
    ) * ((fetcher._MAX_RAW_BYTES // 4100) + 2) + b"</body></html>"
    assert len(body) < fetcher._MAX_CONTENT_LENGTH
    with patch("reference_agent.web.fetcher.urlopen") as urlopen:
        urlopen.return_value = _response(body)
        page = fetch_and_parse("https://example.com/big")
    assert page.title == "big"
    assert len(page.markdown.encode("utf-8")) <= fetcher._MAX_MARKDOWN_BYTES + 100


def test_redirect_handler_checks_each_new_target():
    """The handler itself must validate the Location before following it."""
    from reference_agent.web.fetcher import _PolicyRedirectHandler

    seen: list[str] = []

    def validate(url: str) -> None:
        seen.append(url)
        if "evil" in url:
            raise FetchError(f"host not allowed: {url}")

    handler = _PolicyRedirectHandler(validate)
    req = MagicMock()
    with pytest.raises(FetchError):
        handler.redirect_request(
            req, None, 302, "Found", {}, "https://evil.example.com/next"
        )
    assert "https://evil.example.com/next" in seen


def test_normal_page_still_works():
    """The bounds must not break the happy path."""
    body = b"<html><head><title>Doc</title></head><body><p>hello</p></body></html>"
    with patch("reference_agent.web.fetcher.urlopen") as urlopen:
        urlopen.return_value = _response(body)
        page = fetch_and_parse("https://example.com/page")
    assert page.title == "Doc"
    assert "hello" in page.markdown
