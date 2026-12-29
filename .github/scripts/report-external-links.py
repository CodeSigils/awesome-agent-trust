#!/usr/bin/env python3
"""Report health of non-GitHub external links in README.md without gating CI."""

from __future__ import annotations

import os
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[2]
README_PATH = REPO_ROOT / "README.md"
MAX_WORKERS = 8
TIMEOUT_SECONDS = 15
# Match a link destination rather than a whole link, so that a link whose
# label is itself an image is not truncated at the label's closing bracket:
# `[![badge](badge.svg)](target)` yields the badge and the target separately.
# A label-free match also keeps titled destinations (`](url "Title")`) and
# parentheses inside URLs intact. Inline links and images are parsed; reference
# definitions and raw HTML tags are not.
MARKDOWN_DESTINATION = re.compile(r"\]\(\s*(<[^>]*>|[^\s()]+(?:\([^()]*\)[^\s()]*)*)(?:\s+[^)]*)?\)")
# Destination-centric matching cannot tell a link from an image, so badge
# destinations reach the report as if they were links. Exclude them by suffix on
# the parsed path, so that a query string or fragment cannot disguise one.
IMAGE_SUFFIXES = (".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif")


class LinkResult(NamedTuple):
    url: str
    status: str
    detail: str


def extract_external_links(text: str) -> list[str]:
    """Return sorted, unique non-GitHub HTTP(S) Markdown destinations."""
    links: set[str] = set()
    for raw_target in MARKDOWN_DESTINATION.findall(text):
        target = raw_target.split(maxsplit=1)[0].strip("<>").strip()
        if not target.lower().startswith(("http://", "https://")):
            continue
        try:
            parsed = urlparse(target)
        except ValueError:
            links.add(target)
            continue
        if parsed.path.lower().endswith(IMAGE_SUFFIXES):
            continue
        host = parsed.hostname or ""
        if host == "github.com" or host.endswith(".github.com"):
            continue
        links.add(target)
    return sorted(links)


def _request(url: str, method: str) -> tuple[int, str]:
    request = Request(url, headers={"User-Agent": "awesome-agent-trust-link-monitor"}, method=method)
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.status, response.geturl()


def _http_error_result(url: str, error: HTTPError) -> LinkResult:
    """Classify and close an HTTP error response."""
    try:
        status = "broken" if error.code in {404, 410} else "unknown"
        return LinkResult(url, status, f"HTTP {error.code}")
    finally:
        error.close()


def check_link(url: str) -> LinkResult:
    """Classify a link without treating remote availability as a CI failure."""
    try:
        if not urlparse(url).hostname:
            return LinkResult(url, "unknown", "missing hostname")
        status_code, resolved_url = _request(url, "HEAD")
    except HTTPError as exc:
        if exc.code not in {405, 501}:
            return _http_error_result(url, exc)
        exc.close()
        try:
            status_code, resolved_url = _request(url, "GET")
        except HTTPError as get_exc:
            return _http_error_result(url, get_exc)
        except (URLError, TimeoutError, OSError, ValueError) as get_exc:
            return LinkResult(url, "unknown", type(get_exc).__name__)
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        return LinkResult(url, "unknown", type(exc).__name__)

    state = "redirect" if resolved_url != url else "ok"
    return LinkResult(url, state, f"HTTP {status_code}" + (f" → {resolved_url}" if state == "redirect" else ""))


def render_report(results: list[LinkResult]) -> str:
    """Render a concise, GitHub-summary-friendly link-health report."""
    counts = {state: sum(result.status == state for result in results) for state in ("ok", "redirect", "broken", "unknown")}
    lines = [
        "## External link health",
        "",
        "Advisory only: remote outages, rate limits, and redirects do not fail this workflow.",
        "",
        f"Checked {len(results)} non-GitHub README links: {counts['ok']} ok, {counts['redirect']} redirects, {counts['broken']} broken, {counts['unknown']} unknown.",
        "",
        "| Status | Link | Detail |",
        "| --- | --- | --- |",
    ]
    lines.extend(f"| {result.status} | {result.url} | {result.detail} |" for result in results)
    return "\n".join(lines)


def main() -> int:
    incomplete = False
    try:
        readme = README_PATH.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        # An undecodable README leaves the report empty rather than short of
        # findings, so the run is incomplete and not merely advisory. Reporting
        # the links as zero would claim the list has no external links.
        results: list[LinkResult] = []
        note = f"\n\nCOULD NOT CHECK: {README_PATH}: {exc}"
        incomplete = True
    else:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(check_link, extract_external_links(readme)))
        note = ""
    report = render_report(results) + note
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return 2 if incomplete else 0


if __name__ == "__main__":
    raise SystemExit(main())
