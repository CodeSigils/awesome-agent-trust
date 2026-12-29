from __future__ import annotations

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Self
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from _support import link_reporter


class ExternalLinkReportTests(unittest.TestCase):
    def test_extracts_non_github_http_links(self) -> None:
        text = (
            "[Spec](https://www.w3.org/TR/example) [Repository](https://github.com/org/repo)\n"
            "[Docs](<https://example.org/docs>) [Mail](mailto:help@example.org) [Spec](https://www.w3.org/TR/example)"
        )
        self.assertEqual(
            link_reporter.extract_external_links(text),
            ["https://example.org/docs", "https://www.w3.org/TR/example"],
        )

    def test_malformed_http_targets_do_not_interrupt_valid_checks(self) -> None:
        text = "[bad](https://[broken/path) [empty](http:///path) [ok](https://example.org)"
        with patch.object(link_reporter, "_request", return_value=(200, "https://example.org")) as request:
            statuses = {
                url: link_reporter.check_link(url).status
                for url in link_reporter.extract_external_links(text)
            }
        self.assertEqual(
            statuses,
            {"https://[broken/path": "unknown", "http:///path": "unknown", "https://example.org": "ok"},
        )
        request.assert_called_once_with("https://example.org", "HEAD")

    def test_extracts_target_of_badge_wrapped_link(self) -> None:
        text = (
            "[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)\n"
            "[![CC0](https://img.shields.io/badge/License-CC0-lightgrey.svg)]"
            "(http://creativecommons.org/publicdomain/zero/1.0/)\n"
            '[Docs](https://example.org/docs "Title")\n'
        )
        self.assertEqual(
            link_reporter.extract_external_links(text),
            [
                "http://creativecommons.org/publicdomain/zero/1.0/",
                "https://awesome.re",
                "https://example.org/docs",
            ],
        )

    def test_ignores_image_destinations(self) -> None:
        text = (
            "[![Badge](https://img.shields.io/badge/License-CC0-lightgrey.SVG?style=flat-square)]"
            "(https://example.org/license)\n"
            "[Chart](https://example.org/chart.png?v=2)\n"
            "[Spec](https://example.org/spec#anchor)\n"
        )
        self.assertEqual(
            link_reporter.extract_external_links(text),
            ["https://example.org/license", "https://example.org/spec#anchor"],
        )

    def test_extracts_exactly_the_known_non_github_readme_links(self) -> None:
        # The expectation is ground truth from an independent CommonMark parser,
        # not a recording of what this extractor currently emits. Regenerate it
        # from a parser when the extraction contract changes, never by copying
        # the extractor's own output, or the test freezes the defect instead of
        # guarding against it. The 150-odd GitHub entry links cannot make this
        # brittle: the host filter drops them before they reach the expectation.
        extracted = link_reporter.extract_external_links(
            link_reporter.README_PATH.read_text(encoding="utf-8")
        )
        self.assertEqual(
            extracted,
            [
                "http://creativecommons.org/publicdomain/zero/1.0/",
                "https://a2a-protocol.org/latest/",
                "https://awesome.re",
                "https://datatracker.ietf.org/doc/draft-narajala-courtney-ansv2/",
                "https://eips.ethereum.org/EIPS/eip-8004",
                "https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization",
                "https://www.w3.org/TR/did-core/",
                "https://www.w3.org/TR/vc-data-model-2.0/",
            ],
            "Non-GitHub README links changed. If that change is intended, "
            "regenerate the expected list from a CommonMark parser, never from "
            f"extract_external_links output. Extracted now: {extracted}",
        )

    def test_reports_redirects_and_never_marks_unknown_as_failure(self) -> None:
        results = [
            link_reporter.LinkResult("https://example.org", "ok", "HTTP 200"),
            link_reporter.LinkResult("https://example.net", "redirect", "HTTP 200 → https://www.example.net"),
            link_reporter.LinkResult("https://missing.example", "broken", "HTTP 404"),
            link_reporter.LinkResult("https://slow.example", "unknown", "TimeoutError"),
        ]
        report = link_reporter.render_report(results)
        self.assertIn("1 ok, 1 redirects, 1 broken, 1 unknown", report)
        self.assertIn("Advisory only", report)

    def test_treats_access_denied_as_unknown_and_not_found_as_broken(self) -> None:
        denied = HTTPError("url", 403, "forbidden", {}, None)
        missing = HTTPError("url", 404, "not found", {}, None)
        self.addCleanup(denied.close)
        self.addCleanup(missing.close)
        with patch.object(denied, "close") as close_denied, patch.object(
            link_reporter, "_request", side_effect=denied
        ):
            self.assertEqual(link_reporter.check_link("https://blocked.example").status, "unknown")
        close_denied.assert_called_once_with()
        with patch.object(missing, "close") as close_missing, patch.object(
            link_reporter, "_request", side_effect=missing
        ):
            self.assertEqual(link_reporter.check_link("https://missing.example").status, "broken")
        close_missing.assert_called_once_with()

    def test_fallback_closes_head_and_get_http_errors(self) -> None:
        method_not_allowed = HTTPError("url", 405, "method not allowed", {}, None)
        missing = HTTPError("url", 404, "not found", {}, None)
        self.addCleanup(method_not_allowed.close)
        self.addCleanup(missing.close)
        with patch.object(method_not_allowed, "close") as close_head, patch.object(
            missing, "close"
        ) as close_get, patch.object(
            link_reporter, "_request", side_effect=[method_not_allowed, missing]
        ):
            self.assertEqual(link_reporter.check_link("https://missing.example").status, "broken")
        close_head.assert_called_once_with()
        close_get.assert_called_once_with()

    def test_request_returns_status_and_resolved_url(self) -> None:
        class Response:
            status = 200

            def __enter__(self) -> Self:
                return self

            def __exit__(self, *_: object) -> None:
                return None

            def geturl(self) -> str:
                return "https://example.org/final"

        with patch.object(link_reporter, "urlopen", return_value=Response()):
            self.assertEqual(
                link_reporter._request("https://example.org", "HEAD"),
                (200, "https://example.org/final"),
            )

    def test_fallback_get_network_failure_is_unknown_and_closes_head(self) -> None:
        method_not_allowed = HTTPError("url", 405, "method not allowed", {}, None)
        self.addCleanup(method_not_allowed.close)
        with patch.object(method_not_allowed, "close") as close_head, patch.object(
            link_reporter, "_request", side_effect=[method_not_allowed, URLError("offline")]
        ):
            result = link_reporter.check_link("https://example.org")
        self.assertEqual(result.status, "unknown")
        self.assertIn("URLError", result.detail)
        close_head.assert_called_once_with()

    def test_head_network_failure_is_unknown(self) -> None:
        with patch.object(link_reporter, "_request", side_effect=URLError("offline")):
            result = link_reporter.check_link("https://example.org")
        self.assertEqual(result.status, "unknown")
        self.assertIn("URLError", result.detail)

    def test_main_writes_the_step_summary_when_the_variable_is_set(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            readme = root / "README.md"
            summary = root / "summary.md"
            readme.write_text("[spec](https://example.org/spec)\n", encoding="utf-8")
            with (
                patch.object(link_reporter, "README_PATH", readme),
                patch.object(link_reporter, "_request", return_value=(200, "https://example.org/spec")),
                patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(link_reporter.main(), 0)
            self.assertIn("External link health", summary.read_text(encoding="utf-8"))

    def test_main_returns_0_when_the_readme_is_readable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text("[spec](https://example.org/spec)\n", encoding="utf-8")
            out = io.StringIO()
            with (
                patch.object(link_reporter, "README_PATH", path),
                patch.object(link_reporter, "_request", return_value=(200, "https://example.org/spec")),
                redirect_stdout(out),
            ):
                code = link_reporter.main()
        self.assertEqual(code, 0)
        self.assertNotIn("COULD NOT CHECK", out.getvalue())

    def test_main_reports_an_unreadable_readme_instead_of_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_bytes(b"# Title\n\xff\xfe broken\n")
            out = io.StringIO()
            with patch.object(link_reporter, "README_PATH", path), redirect_stdout(out):
                code = link_reporter.main()
        self.assertEqual(code, 2)
        self.assertIn("COULD NOT CHECK", out.getvalue())


if __name__ == "__main__":
    unittest.main()
