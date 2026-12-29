from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime, timezone
from pathlib import Path
from typing import ClassVar, Self
from unittest.mock import call, patch
from urllib.error import HTTPError, URLError

SCRIPTS_DIR = Path(__file__).parents[1] / ".github" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
SPEC = importlib.util.spec_from_file_location("validate_repos", SCRIPTS_DIR / "validate-repos.py")
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)

GH_API_SPEC = importlib.util.spec_from_file_location("gh_api", SCRIPTS_DIR / "gh_api.py")
assert GH_API_SPEC and GH_API_SPEC.loader
gh_api = importlib.util.module_from_spec(GH_API_SPEC)
GH_API_SPEC.loader.exec_module(gh_api)

SETTINGS_SPEC = importlib.util.spec_from_file_location(
    "verify_repository_settings", SCRIPTS_DIR / "verify-repository-settings.py"
)
assert SETTINGS_SPEC and SETTINGS_SPEC.loader
settings_verifier = importlib.util.module_from_spec(SETTINGS_SPEC)
SETTINGS_SPEC.loader.exec_module(settings_verifier)

LINK_REPORT_SPEC = importlib.util.spec_from_file_location(
    "report_external_links", SCRIPTS_DIR / "report-external-links.py"
)
assert LINK_REPORT_SPEC and LINK_REPORT_SPEC.loader
link_reporter = importlib.util.module_from_spec(LINK_REPORT_SPEC)
LINK_REPORT_SPEC.loader.exec_module(link_reporter)

TRIAGE_SPEC = importlib.util.spec_from_file_location(
    "report_advisory_triage", SCRIPTS_DIR / "report-advisory-triage.py"
)
assert TRIAGE_SPEC and TRIAGE_SPEC.loader
triage_reporter = importlib.util.module_from_spec(TRIAGE_SPEC)
TRIAGE_SPEC.loader.exec_module(triage_reporter)

LINK_CHECK_SPEC = importlib.util.spec_from_file_location(
    "check_markdown_links", SCRIPTS_DIR / "check-markdown-links.py"
)
assert LINK_CHECK_SPEC and LINK_CHECK_SPEC.loader
link_checker = importlib.util.module_from_spec(LINK_CHECK_SPEC)
LINK_CHECK_SPEC.loader.exec_module(link_checker)

FRESHNESS_SPEC = importlib.util.spec_from_file_location(
    "report_action_freshness", SCRIPTS_DIR / "report-action-freshness.py"
)
assert FRESHNESS_SPEC and FRESHNESS_SPEC.loader
freshness_reporter = importlib.util.module_from_spec(FRESHNESS_SPEC)
FRESHNESS_SPEC.loader.exec_module(freshness_reporter)


class ExtractReposTests(unittest.TestCase):
    def test_extracts_normalized_unique_repository_links(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(
                "[One](https://github.com/owner/repo)\n"
                "[File](https://github.com/owner/repo/blob/main/file.md)\n"
                "[Incomplete](https://github.com/owner)\n",
                encoding="utf-8",
            )
            self.assertEqual(validator.extract_repos(path), {"owner/repo"})


class CheckRepoTests(unittest.TestCase):
    def public_metadata(self) -> dict[str, object]:
        return {
            "visibility": "public", "private": False, "archived": False,
            "stargazers_count": 10, "description": "Meaningful public repository",
            "license": {"spdx_id": "MIT"}, "pushed_at": "2026-09-01T00:00:00Z",
        }

    def test_non_public_repositories_fail_even_when_authenticated(self) -> None:
        for visibility, private in (("internal", False), ("private", True), ("public", True)):
            data = dict(self.public_metadata(), visibility=visibility, private=private)
            with self.subTest(data=data), patch.object(validator, "fetch_json", return_value=data):
                result = validator.check_repo("org/repo", token="test-token")
                self.assertEqual(result["errors"], ["NOT_PUBLIC"])

    def test_malformed_metadata_fails_without_quality_signals(self) -> None:
        valid = self.public_metadata()
        cases = [None, [], {}, *({k: v for k, v in valid.items() if k != field} for field in valid)]
        for field, value in (
            ("visibility", "unknown"), ("private", 0), ("archived", "false"),
            ("stargazers_count", None), ("stargazers_count", True), ("stargazers_count", -1),
            ("description", 42), ("license", "MIT"), ("pushed_at", ""), ("pushed_at", []),
        ):
            cases.append({**valid, field: value})
        for data in cases:
            with self.subTest(data=data), patch.object(validator, "fetch_json", return_value=data):
                result = validator.check_repo("owner/repo")
                self.assertEqual(result["errors"], ["API_ERROR"])
                self.assertTrue(result["detail"])

    def test_nullable_fields_do_not_invent_activity(self) -> None:
        data = dict(self.public_metadata(), pushed_at=None, description=None, license=None)
        with patch.object(validator, "fetch_json", return_value=data):
            result = validator.check_repo("org/repo")
        self.assertEqual(set(result["errors"]), {"NO_LICENSE", "WEAK_DESC"})
        self.assertIsNone(result["last_commit_days_ago"])

    def test_timezone_missing_is_api_error(self) -> None:
        metadata = dict(self.public_metadata(), pushed_at="2026-09-01T00:00:00")
        with patch.object(validator, "fetch_json", return_value=metadata):
            result = validator.check_repo("owner/repo")
        self.assertEqual(result["errors"], ["API_ERROR"])

    def test_404_is_not_found(self) -> None:
        error = HTTPError("url", 404, "missing", {}, None)
        self.addCleanup(error.close)
        with patch.object(validator, "fetch_json", side_effect=error):
            self.assertEqual(validator.check_repo("owner/repo")["errors"], ["NOT_FOUND"])

    def test_token_scoped_404_retries_without_credentials(self) -> None:
        scoped_404 = HTTPError("url", 404, "not visible to token", {}, None)
        self.addCleanup(scoped_404.close)
        metadata = self.public_metadata()
        with patch.object(validator, "fetch_json", side_effect=[scoped_404, metadata]) as fetch:
            result = validator.check_repo(
                "owner/repo",
                token="scoped-token",
                now=datetime(2026, 10, 1, tzinfo=timezone.utc),
            )
        self.assertEqual(result["errors"], [])
        self.assertIsNone(fetch.call_args_list[1].kwargs.get("token"))

    def test_token_scoped_404_is_not_found_only_after_anonymous_retry(self) -> None:
        error = HTTPError("url", 404, "missing", {}, None)
        self.addCleanup(error.close)
        with patch.object(validator, "fetch_json", side_effect=[error, error]) as fetch:
            result = validator.check_repo("owner/repo", token="scoped-token")
        self.assertEqual(result["errors"], ["NOT_FOUND"])
        self.assertEqual(fetch.call_count, 2)

    def test_token_scoped_404_fallback_http_error_is_api_error(self) -> None:
        scoped_404 = HTTPError("url", 404, "not visible to token", {}, None)
        fallback_500 = HTTPError("url", 500, "server error", {}, None)
        self.addCleanup(scoped_404.close)
        self.addCleanup(fallback_500.close)
        with patch.object(validator, "fetch_json", side_effect=[scoped_404, fallback_500]):
            result = validator.check_repo("owner/repo", token="scoped-token")
        self.assertEqual(result["errors"], ["API_ERROR"])
        self.assertIn("without credentials", result["detail"])

    def test_token_scoped_404_fallback_network_failure_is_api_error(self) -> None:
        scoped_404 = HTTPError("url", 404, "not visible to token", {}, None)
        self.addCleanup(scoped_404.close)
        with patch.object(validator, "fetch_json", side_effect=[scoped_404, URLError("offline")]):
            result = validator.check_repo("owner/repo", token="scoped-token")
        self.assertEqual(result["errors"], ["API_ERROR"])
        self.assertIn("offline", result["detail"])

    def test_rate_limit_is_api_error_not_not_found(self) -> None:
        error = HTTPError("url", 403, "rate limited", {}, None)
        self.addCleanup(error.close)
        with patch.object(validator, "fetch_json", side_effect=error):
            result = validator.check_repo("owner/repo")
        self.assertEqual(result["errors"], ["API_ERROR"])
        self.assertIn("403", result["detail"])

    def test_network_failure_is_api_error(self) -> None:
        with patch.object(validator, "fetch_json", side_effect=URLError("offline")):
            self.assertEqual(validator.check_repo("owner/repo")["errors"], ["API_ERROR"])

    def test_non_string_pushed_at_is_api_error(self) -> None:
        metadata = dict(self.public_metadata(), pushed_at=12345)
        with patch.object(validator, "fetch_json", return_value=metadata):
            result = validator.check_repo("owner/repo")
        self.assertEqual(result["errors"], ["API_ERROR"])
        self.assertEqual(result["last_commit_days_ago"], None)

    def test_quality_and_archive_signals(self) -> None:
        metadata = {
            **self.public_metadata(),
            "stargazers_count": 2,
            "description": "short",
            "pushed_at": "2024-01-01T00:00:00Z",
            "archived": True,
            "license": None,
        }
        now = datetime(2026, 1, 2, tzinfo=timezone.utc)
        with patch.object(validator, "fetch_json", return_value=metadata):
            result = validator.check_repo("owner/repo", now=now)
        self.assertEqual(
            set(result["errors"]),
            {"ARCHIVED", "NO_LICENSE", "WEAK_DESC", "LOW_STARS", "INACTIVE"},
        )


class TokenTests(unittest.TestCase):
    def test_prefers_environment_token(self) -> None:
        with patch.dict(os.environ, {"GH_TOKEN": "workflow-token"}, clear=True):
            self.assertEqual(validator.resolve_token(), "workflow-token")

    def test_falls_back_to_github_cli(self) -> None:
        completed = gh_api.subprocess.CompletedProcess([], 0, "cli-token\n", "")
        with patch.dict(os.environ, {}, clear=True), patch.object(
            gh_api.subprocess, "run", return_value=completed
        ):
            self.assertEqual(validator.resolve_token(), "cli-token")

    def test_returns_none_when_github_cli_is_missing_or_times_out(self) -> None:
        for error in (OSError("missing"), gh_api.subprocess.TimeoutExpired("gh", 5)):
            with self.subTest(error=type(error).__name__), patch.dict(
                os.environ, {}, clear=True
            ), patch.object(gh_api.subprocess, "run", side_effect=error):
                self.assertIsNone(gh_api.resolve_token())


class ExceptionTests(unittest.TestCase):
    def test_malformed_reason_and_nested_checks_report_errors(self) -> None:
        for change in ({"reason": None}, {"reason": 123}, {"checks": [["LOW_STARS"]]},
                       {"checks": [{"name": "LOW_STARS"}]}):
            with self.subTest(change=change):
                item = {"repo": "owner/repo", "checks": ["LOW_STARS"],
                        "reason": "Evidence sufficient for review", "review_after": "2027-01-01"}
                with patch.object(Path, "read_text", return_value=json.dumps({"exceptions": [item | change]})):
                    _, errors = validator.load_exceptions(Path("unused"), today=date(2026, 9, 14))
                self.assertTrue(errors)

    def test_loads_current_evidence_backed_exception(self) -> None:
        payload = {
            "exceptions": [{
                "repo": "owner/repo",
                "checks": ["LOW_STARS"],
                "reason": "Independent interoperability verification is documented.",
                "review_after": "2027-01-01",
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exceptions.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            exceptions, errors = validator.load_exceptions(path, today=date(2026, 1, 1))
        self.assertEqual(exceptions, {"owner/repo": {"LOW_STARS"}})
        self.assertEqual(errors, [])

    def test_rejects_expired_or_hard_failure_exception(self) -> None:
        payload = {
            "exceptions": [{
                "repo": "owner/repo",
                "checks": ["NOT_FOUND"],
                "reason": "This reason is long enough to be reviewed.",
                "review_after": "2025-01-01",
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exceptions.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            exceptions, errors = validator.load_exceptions(path, today=date(2026, 1, 1))
        self.assertEqual(exceptions, {})
        self.assertTrue(any("unsupported" in error for error in errors))
        self.assertTrue(any("expired" in error for error in errors))

    def test_expired_exception_is_not_applied(self) -> None:
        payload = {
            "exceptions": [{
                "repo": "owner/repo",
                "checks": ["LOW_STARS"],
                "reason": "This reason is long enough to be reviewed.",
                "review_after": "2025-01-01",
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exceptions.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            exceptions, errors = validator.load_exceptions(path, today=date(2026, 1, 1))
        self.assertEqual(exceptions, {})
        self.assertEqual(errors, ["owner/repo: exception expired on 2025-01-01"])

    def test_rejects_invalid_top_level_shape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exceptions.json"
            path.write_text("[]", encoding="utf-8")
            exceptions, errors = validator.load_exceptions(path)
        self.assertEqual(exceptions, {})
        self.assertTrue(any("must be a list" in error for error in errors))

    def test_rejects_unhashable_repo_without_crashing(self) -> None:
        payload = {
            "exceptions": [{
                "repo": ["owner", "repo"],
                "checks": ["LOW_STARS"],
                "reason": "This reason is long enough to be reviewed.",
                "review_after": "2027-01-01",
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exceptions.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            exceptions, errors = validator.load_exceptions(path, today=date(2026, 1, 1))
        self.assertEqual(exceptions, {})
        self.assertTrue(any("invalid repository name" in error for error in errors))

    def test_rejects_non_string_check_entries_without_crashing(self) -> None:
        payload = {
            "exceptions": [{
                "repo": "owner/repo",
                "checks": [1, "LOW_STARS"],
                "reason": "This reason is long enough to be reviewed.",
                "review_after": "2027-01-01",
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exceptions.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            exceptions, errors = validator.load_exceptions(path, today=date(2026, 1, 1))
        self.assertEqual(exceptions, {})
        self.assertTrue(any("must contain only strings" in error for error in errors))

    def test_reports_unreadable_exception_file(self) -> None:
        with patch.object(Path, "read_text", side_effect=OSError("denied")):
            exceptions, errors = validator.load_exceptions(Path("exceptions.json"))
        self.assertEqual(exceptions, {})
        self.assertTrue(any("cannot read" in error for error in errors))

    def test_reports_structural_exception_errors(self) -> None:
        valid = {
            "repo": "owner/repo",
            "checks": ["LOW_STARS"],
            "reason": "This reason is long enough to be reviewed.",
            "review_after": "2027-01-01",
        }
        cases = [
            (["bad"], "must be an object"),
            ([valid, valid], "duplicate exception"),
            ([{**valid, "checks": "LOW_STARS"}], "checks must be a list"),
            ([{**valid, "checks": []}], "checks must not be empty"),
            ([{**valid, "review_after": "not-a-date"}], "review_after must be an ISO date"),
        ]
        for entries, expected in cases:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "exceptions.json"
                path.write_text(json.dumps({"exceptions": entries}), encoding="utf-8")
                _, errors = validator.load_exceptions(path, today=date(2026, 1, 1))
                self.assertTrue(any(expected in error for error in errors), errors)


class BaselineTests(unittest.TestCase):
    def test_case_only_changes_preserve_repository_signals_but_not_link_labels(self) -> None:
        baseline = {("LOW_STARS", "Acme/Project"), ("UNVALIDATED_LINK", "Example (example.org)")}
        flags = {"LOW_STARS": ["acme/project"], "UNVALIDATED_LINK": ["example (example.org)"]}
        self.assertEqual(validator.unlisted_advisories(baseline, {"acme/project"}), set())
        _, new, resolved = validator.compare_advisories(flags, baseline, complete=True)
        self.assertEqual(new, {("UNVALIDATED_LINK", "example (example.org)")})
        self.assertEqual(resolved, {("UNVALIDATED_LINK", "Example (example.org)")})

    def test_duplicate_baseline_identifiers_are_case_insensitive(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "baseline.json"
            path.write_text(json.dumps({"reviewed": "2026-01-01", "advisories": {
                "LOW_STARS": ["org/project", "Org/Project"]}}), encoding="utf-8")
            _, errors = validator.load_advisory_baseline(path)
        self.assertIn("duplicate repository", errors[0])

    def test_loads_advisories_as_observed_pairs(self) -> None:
        payload = {
            "reviewed": "2026-08-16",
            "advisories": {"LOW_STARS": ["owner/repo"]},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "baseline.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            baseline, errors = validator.load_advisory_baseline(path)
        self.assertEqual(baseline, {("LOW_STARS", "owner/repo")})
        self.assertEqual(errors, [])

    def test_rejects_unknown_advisory(self) -> None:
        payload = {
            "reviewed": "2026-08-16",
            "advisories": {"NOT_FOUND": ["owner/repo"]},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "baseline.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            baseline, errors = validator.load_advisory_baseline(path)
        self.assertEqual(baseline, set())
        self.assertTrue(any("unsupported" in error for error in errors))

    def test_partial_metadata_never_claims_resolved_advisories(self) -> None:
        baseline = {("LOW_STARS", "owner/repo")}
        current, new, resolved = validator.compare_advisories({}, baseline, complete=False)
        self.assertEqual((current, new, resolved), (set(), set(), set()))

    def test_complete_metadata_reports_resolved_advisories(self) -> None:
        baseline = {("LOW_STARS", "owner/repo")}
        _, _, resolved = validator.compare_advisories({}, baseline, complete=True)
        self.assertEqual(resolved, baseline)

    def test_reports_unreadable_baseline_file(self) -> None:
        with patch.object(Path, "read_text", side_effect=OSError("denied")):
            baseline, errors = validator.load_advisory_baseline(Path("baseline.json"))
        self.assertEqual(baseline, set())
        self.assertTrue(any("cannot read" in error for error in errors))

    def test_reports_structural_baseline_errors(self) -> None:
        cases = [
            ({"reviewed": "2026-01-01", "advisories": []}, "must be an object"),
            ({"reviewed": "not-a-date", "advisories": {}}, "'reviewed' must be an ISO date"),
            (
                {"reviewed": "2026-01-01", "advisories": {"LOW_STARS": "owner/repo"}},
                "must be a list of repositories",
            ),
        ]
        for payload, expected in cases:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "baseline.json"
                path.write_text(json.dumps(payload), encoding="utf-8")
                _, errors = validator.load_advisory_baseline(path)
                self.assertTrue(any(expected in error for error in errors), errors)


class DescriptionTests(unittest.TestCase):
    def test_finds_bare_entries(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(
                "# Projects\n"
                "- [Bare](https://example.com)\n"
                "- [Good](https://example.com/good) - Useful description.\n",
                encoding="utf-8",
            )
            self.assertEqual(validator.check_readme_descriptions(path), [(2, "- [Bare](https://example.com)")])


class OrderingTests(unittest.TestCase):
    def test_accepts_alphabetical_entries_and_ignores_contents(self) -> None:
        text = (
            "## Contents\n"
            "- [Zed](https://example.com/zed)\n"
            "- [Alpha](https://example.com/alpha)\n\n"
            "## Projects\n"
            "Some prose that is not an entry.\n"
            "- [alpha](https://example.com/a) - A.\n"
            "- [Beta](https://example.com/b) - B.\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(validator.check_readme_ordering(path), [])

    def test_reports_misordered_category(self) -> None:
        text = (
            "## Projects\n"
            "- [Zulu](https://example.com/z) - Z.\n"
            "- [Alpha](https://example.com/a) - A.\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(validator.check_readme_ordering(path), ["Projects"])


class GhApiTests(unittest.TestCase):
    def test_retries_transient_failures_then_succeeds(self) -> None:
        attempts = 0

        class Response:
            def __enter__(self) -> Self:
                return self

            def __exit__(self, *_: object) -> None:
                return None

            def read(self) -> bytes:
                return b'{"ok": true}'

        def flaky(_: str, **__: object) -> Response:
            nonlocal attempts
            attempts += 1
            if attempts < 3:
                raise URLError("offline")
            return Response()

        with patch.object(gh_api, "urlopen", side_effect=flaky):
            data = gh_api.fetch_json("https://api.github.com/repos/owner/repo", max_retries=3)
        self.assertEqual(data, {"ok": True})
        self.assertEqual(attempts, 3)

    def test_does_not_retry_http_errors(self) -> None:
        error = HTTPError("url", 403, "rate limited", {}, None)
        self.addCleanup(error.close)
        with patch.object(gh_api, "urlopen", side_effect=error) as fake, self.assertRaises(HTTPError):
            gh_api.fetch_json("https://api.github.com/repos/owner/repo", max_retries=3)
        self.assertEqual(fake.call_count, 1, "HTTP errors are not transient and must not be retried")

    def test_sends_authorization_header_when_a_token_is_given(self) -> None:
        class Response:
            def __enter__(self) -> Self:
                return self

            def __exit__(self, *_: object) -> None:
                return None

            def read(self) -> bytes:
                return b"{}"

        with patch.object(gh_api, "urlopen", return_value=Response()) as fake:
            gh_api.fetch_json("https://api.github.com/repos/owner/repo", token="secret")
        request = fake.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer secret")

    def test_raises_the_last_transient_error_after_retries_are_exhausted(self) -> None:
        with patch.object(gh_api, "urlopen", side_effect=URLError("offline")) as fake:
            with self.assertRaises(URLError):
                gh_api.fetch_json("https://api.github.com/repos/owner/repo", max_retries=2)
        self.assertEqual(fake.call_count, 2)

    def test_mask_token_replaces_token_in_text(self) -> None:
        self.assertEqual(
            gh_api.mask_token("Request https://x?token=secret failed", "secret"),
            "Request https://x?token=*** failed",
        )

    def test_mask_token_returns_text_unchanged_without_token(self) -> None:
        self.assertEqual(gh_api.mask_token("plain output", None), "plain output")

    def test_zero_retries_raises_runtime_error_not_none(self) -> None:
        with patch.object(gh_api, "urlopen") as fake, self.assertRaises(RuntimeError):
            gh_api.fetch_json("https://api.github.com/repos/owner/repo", max_retries=0)
        fake.assert_not_called()


class BaselineAuditTests(unittest.TestCase):
    def test_groups_low_stars_entries_by_threshold(self) -> None:
        baseline = {
            ("LOW_STARS", "big/repo"),
            ("LOW_STARS", "edge/repo"),
            ("LOW_STARS", "little/repo"),
            ("LOW_STARS", "gone/repo"),
            ("LOW_STARS", "archived/repo"),
            ("LOW_STARS", "broken/repo"),
            ("INACTIVE", "ignored/repo"),
        }
        states = {
            "big/repo": {"stars": 12, "errors": []},
            "edge/repo": {"stars": validator.STAR_THRESHOLD, "errors": ["LOW_STARS"]},
            "little/repo": {"stars": 3, "errors": ["LOW_STARS"]},
            "gone/repo": {"stars": 0, "errors": ["NOT_FOUND"]},
            "archived/repo": {"stars": 7, "errors": ["ARCHIVED"]},
            "broken/repo": {"stars": 0, "errors": ["API_ERROR"], "detail": "offline"},
        }

        def fake_check(repo: str, **_: object) -> dict[str, object]:
            state = states[repo]
            return {
                "repo": repo,
                "stars": state["stars"],
                "errors": state["errors"],
                "detail": state.get("detail", ""),
            }

        with patch.object(validator, "check_repo", side_effect=fake_check):
            resolved, still_below, unavailable, api_errors = validator.audit_low_stars(baseline)

        self.assertEqual([entry["repo"] for entry in resolved], ["big/repo", "edge/repo"])
        self.assertEqual([entry["repo"] for entry in still_below], ["little/repo"])
        self.assertEqual([entry["repo"] for entry in unavailable], ["archived/repo", "gone/repo"])
        self.assertEqual([entry["repo"] for entry in api_errors], ["broken/repo"])
        self.assertEqual(
            {entry["repo"]: entry["reason"] for entry in unavailable},
            {"archived/repo": "ARCHIVED", "gone/repo": "NOT_FOUND"},
        )

    def test_audit_ignores_non_low_stars_advisories(self) -> None:
        with patch.object(validator, "check_repo") as fake:
            resolved, still_below, unavailable, api_errors = validator.audit_low_stars(
                {("INACTIVE", "sleepy/repo")}
            )
        fake.assert_not_called()
        self.assertEqual((resolved, still_below, unavailable, api_errors), ([], [], [], []))


def extract_run_block(workflow: str, marker: str) -> str:
    lines = workflow.splitlines()
    for index, line in enumerate(lines):
        match = re.match(r"^(\s*)(?:-\s*)?run: \|\s*$", line)
        if not match:
            continue
        body_indent = line.index("run:") + 2
        body: list[str] = []
        for following in lines[index + 1:]:
            if following.strip() and len(following) - len(following.lstrip()) < body_indent:
                break
            body.append(following[body_indent:] if following.strip() else "")
        block = "\n".join(body)
        if marker in block:
            return block
    raise AssertionError(f"no run block containing {marker!r}")


class FreshnessWorkflowTests(unittest.TestCase):
    def test_workflow_runs_advisory_reports_without_duplicate_full_validation(self) -> None:
        workflow = (SCRIPTS_DIR.parent / "workflows" / "dependency-freshness.yml").read_text()
        self.assertIn("report-action-freshness.py", workflow)
        self.assertIn("report-external-links.py", workflow)
        self.assertIn("report-advisory-triage.py", workflow)
        self.assertNotIn("validate-repos.py", workflow)
        self.assertNotIn("npm ci", workflow)
        self.assertNotIn("setup-node", workflow)
        self.assertIn("concurrency:", workflow)
        self.assertIn("timeout-minutes:", workflow)

    def test_extracts_the_validator_block_when_another_run_block_exists(self) -> None:
        workflow = (
            "steps:\n"
            "  - run: |\n"
            "      echo first\n"
            "  - run: |\n"
            "      tee /tmp/validator.log\n"
        )
        self.assertEqual(extract_run_block(workflow, "/tmp/validator.log"), "tee /tmp/validator.log")


class RepositorySettingsTests(unittest.TestCase):
    protection: ClassVar[dict[str, object]] = {
        "required_status_checks": {
            "contexts": ["secret-scan", "validate-repos", "awesome-lint"],
            "strict": False,
        },
        "enforce_admins": {"enabled": True},
        "required_linear_history": {"enabled": True},
        "required_conversation_resolution": {"enabled": True},
    }

    def test_accepts_expected_protection(self) -> None:
        self.assertEqual(settings_verifier.evaluate_protection(self.protection), [])

    def test_unusable_protection_response_is_incomplete(self) -> None:
        with (
            patch.object(settings_verifier, "resolve_token", return_value="test"),
            patch.object(settings_verifier, "fetch_json", return_value=[]),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(settings_verifier.main(), 2)

    def test_malformed_check_names_report_drift_without_crashing(self) -> None:
        data = dict(self.protection, required_status_checks={"contexts": [{}], "strict": False})
        self.assertIn("required checks differ", settings_verifier.evaluate_protection(data)[0])

    def test_linear_history_and_resolution_are_required_independently(self) -> None:
        for field, label in (
            ("required_linear_history", "linear history"),
            ("required_conversation_resolution", "conversations"),
        ):
            for value in (None, {}, {"enabled": False}, {"enabled": "true"}):
                with self.subTest(field=field, value=value):
                    protection = self.protection.copy()
                    if value is None:
                        del protection[field]
                    else:
                        protection[field] = value
                    errors = settings_verifier.evaluate_protection(protection)
                    self.assertEqual(len(errors), 1)
                    self.assertIn(label, errors[0])

    def test_reports_missing_checks_and_admin_enforcement(self) -> None:
        protection = {
            **self.protection,
            "required_status_checks": {"contexts": ["awesome-lint"], "strict": True},
            "enforce_admins": {"enabled": False},
        }
        errors = settings_verifier.evaluate_protection(protection)
        self.assertEqual(len(errors), 3)
        self.assertTrue(any("required checks" in error for error in errors))
        self.assertTrue(any("up-to-date" in error or "up to date" in error for error in errors))
        self.assertTrue(any("administrators" in error for error in errors))

    def test_main_returns_2_without_a_token(self) -> None:
        out = io.StringIO()
        with patch.object(settings_verifier, "resolve_token", return_value=None), redirect_stdout(out):
            code = settings_verifier.main()
        self.assertEqual(code, 2)
        self.assertIn("authenticate", out.getvalue())

    def test_main_returns_2_when_github_cannot_be_read(self) -> None:
        for failure in (
            HTTPError("url", 403, "forbidden", {}, None),
            URLError("offline"),
            ValueError("invalid JSON"),
        ):
            if isinstance(failure, HTTPError):
                self.addCleanup(failure.close)
            with (
                self.subTest(failure=failure),
                patch.object(settings_verifier, "resolve_token", return_value="test-token"),
                patch.object(settings_verifier, "fetch_json", side_effect=failure),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(settings_verifier.main(), 2)

    def test_main_returns_1_for_settings_drift(self) -> None:
        out = io.StringIO()
        drift = {"required_status_checks": {}, "enforce_admins": {"enabled": False}}
        with (
            patch.object(settings_verifier, "resolve_token", return_value="test-token"),
            patch.object(settings_verifier, "fetch_json", return_value=drift),
            redirect_stdout(out),
        ):
            code = settings_verifier.main()
        self.assertEqual(code, 1)
        self.assertIn("SETTINGS DRIFT", out.getvalue())

    def test_main_returns_0_for_expected_protection(self) -> None:
        out = io.StringIO()
        with (
            patch.object(settings_verifier, "resolve_token", return_value="test-token"),
            patch.object(settings_verifier, "fetch_json", return_value=self.protection),
            redirect_stdout(out),
        ):
            code = settings_verifier.main()
        self.assertEqual(code, 0)
        self.assertIn("PASS:", out.getvalue())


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


class AdvisoryTriageReportTests(unittest.TestCase):
    def test_reports_signal_counts_and_exception_status(self) -> None:
        report, annotations = triage_reporter.render_report(
            baseline={"advisories": {"LOW_STARS": ["one/repo", "two/repo"], "NO_LICENSE": ["one/repo"]}},
            exceptions={"exceptions": [{"repo": "one/repo", "review_after": "2026-09-14"}, {"repo": "two/repo", "review_after": "2026-09-16"}]},
            today=date(2026, 9, 15),
        )
        self.assertIn("LOW_STARS` | 2", report)
        self.assertIn("Exception reviews overdue: **1**", report)
        self.assertIn("two/repo` | 2026-09-16 | current", report)
        self.assertIn("**Action needed:**", report)
        self.assertLess(report.index("one/repo` | 2026-09-14 | overdue"), report.index("two/repo` | 2026-09-16 | current"))
        self.assertEqual(
            annotations,
            ["::warning title=Advisory triage::Exception one/repo review is overdue (review_after=2026-09-14); refresh evidence/review_after or remove the exception"],
        )

    def test_malformed_inputs_are_reported_without_raising(self) -> None:
        report, annotations = triage_reporter.render_report(baseline=None, exceptions={"exceptions": "bad"}, today=date(2026, 9, 15))
        self.assertIn("Unable to read advisory baseline", report)
        self.assertIn("`exceptions` is not a list", report)
        self.assertEqual(annotations, [])

    def test_load_json_rejects_a_non_object_top_level_value(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "state.json"
            path.write_text("[]", encoding="utf-8")
            with patch.object(triage_reporter, "REPO_ROOT", root):
                value, error = triage_reporter.load_json(path)
        self.assertIsNone(value)
        self.assertIn("top-level value must be an object", error or "")

    def test_render_report_marks_invalid_advisories_and_exception_entries(self) -> None:
        report, annotations = triage_reporter.render_report(
            baseline={"advisories": []},
            exceptions={"exceptions": ["bad", {"repo": "owner/repo", "review_after": "not-a-date"}]},
            today=date(2026, 9, 15),
        )
        self.assertIn("`advisories` is not an object.", report)
        self.assertIn("*(invalid entry)*", report)
        self.assertIn("invalid date", report)
        self.assertIn("**Action needed:**", report)
        self.assertTrue(any("Invalid exception entry" in item for item in annotations))
        self.assertTrue(any("owner/repo has invalid review_after" in item for item in annotations))

    def test_main_writes_the_step_summary_when_the_variable_is_set(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            baseline = root / "baseline.json"
            exceptions = root / "exceptions.json"
            summary = root / "summary.md"
            baseline.write_text('{"advisories": {}}', encoding="utf-8")
            exceptions.write_text('{"exceptions": []}', encoding="utf-8")
            with (
                patch.object(triage_reporter, "BASELINE_PATH", baseline),
                patch.object(triage_reporter, "EXCEPTIONS_PATH", exceptions),
                patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(triage_reporter.main(), 0)
            summary_text = summary.read_text(encoding="utf-8")
            self.assertIn("Advisory triage", summary_text)
            self.assertNotIn("Action needed", summary_text)
            self.assertNotIn("::warning", summary_text)

    def test_main_emits_annotations_to_stdout_but_not_step_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            baseline = root / "baseline.json"
            exceptions = root / "exceptions.json"
            summary = root / "summary.md"
            baseline.write_text('{"advisories": {}}', encoding="utf-8")
            exceptions.write_text('{"exceptions": [{"repo": "owner/repo", "review_after": "2020-01-01"}]}', encoding="utf-8")
            output = io.StringIO()
            with (
                patch.object(triage_reporter, "BASELINE_PATH", baseline),
                patch.object(triage_reporter, "EXCEPTIONS_PATH", exceptions),
                patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}),
                redirect_stdout(output),
            ):
                self.assertEqual(triage_reporter.main(), 0)
            stdout = output.getvalue()
            summary_text = summary.read_text(encoding="utf-8")
            self.assertIn("::warning title=Advisory triage::Exception owner/repo review is overdue", stdout)
            self.assertIn("**Action needed:**", stdout)
            self.assertIn("**Action needed:**", summary_text)
            self.assertNotIn("::warning", summary_text)

    def test_entry_point_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            summary = Path(directory) / "summary.md"
            result = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "report-advisory-triage.py")],
                env={**os.environ, "GITHUB_STEP_SUMMARY": str(summary)},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Advisory triage", summary.read_text(encoding="utf-8"))

    def test_main_exits_2_when_state_files_cannot_be_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = io.StringIO()
            with (
                patch.object(triage_reporter, "REPO_ROOT", root),
                patch.object(triage_reporter, "BASELINE_PATH", root / "missing-baseline.json"),
                patch.object(triage_reporter, "EXCEPTIONS_PATH", root / "missing-exceptions.json"),
                redirect_stdout(output),
            ):
                self.assertEqual(triage_reporter.main(), 2)
        self.assertIn("COULD NOT CHECK", output.getvalue())


class EntryLinkFlagsTests(unittest.TestCase):
    def test_extracts_entry_links_and_skips_anchors(self) -> None:
        text = (
            "## Projects\n"
            "- [Alpha](https://github.com/org/repo) - A.\n"
            "- [Spec](https://www.w3.org/TR/example).\n"
            "- [Anchor](#projects)\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(text, encoding="utf-8")
            entries = validator.extract_entry_links(path)
        self.assertEqual(
            entries,
            [
                (2, "Alpha", "https://github.com/org/repo"),
                (3, "Spec", "https://www.w3.org/TR/example"),
            ],
        )

    def test_strips_trailing_punctuation_from_entry_urls(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text("- [Trailing](https://example.com/a,)\n", encoding="utf-8")
            entries = validator.extract_entry_links(path)
        self.assertEqual(entries, [(1, "Trailing", "https://example.com/a")])

    def test_extract_entry_links_matches_supported_entry_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(
                "\n".join(
                    [
                        "- [Repo](https://github.com/org/repo) - Description.",
                        "- [Site](https://example.org/docs)",
                        "- [Anchor](#agent-identity--cryptographic-identity)",
                        "* [Star](https://example.org/star)",
                        "[No bullet](https://example.org/nobullet)",
                        "- Not a link",
                        "",
                        "## Section",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            entries = validator.extract_entry_links(path)

        self.assertEqual(
            entries,
            [
                (1, "Repo", "https://github.com/org/repo"),
                (2, "Site", "https://example.org/docs"),
            ],
        )

    def test_classifies_github_code_hosts_and_external(self) -> None:
        self.assertEqual(validator.classify_entry_link("https://github.com/org/repo")[0], "github")
        for host in ("gitlab.com", "codeberg.org", "git.sr.ht", "bitbucket.org"):
            with self.subTest(host=host):
                category, found = validator.classify_entry_link(f"https://{host}/org/project")
                self.assertEqual((category, found), ("code_host", host))
        self.assertEqual(validator.classify_entry_link("https://keydrift.dev")[0], "external")

    def test_flags_only_unvalidated_hosts(self) -> None:
        entries = [
            (1, "Repo", "https://github.com/org/repo"),
            (2, "GitLab Project", "https://gitlab.com/org/project"),
            (3, "Spec", "https://www.w3.org/TR/example"),
        ]
        flags = validator.entry_flags_for(entries)
        self.assertEqual(flags["UNVALIDATED_HOST"], ["GitLab Project (gitlab.com)"])
        self.assertEqual(flags["UNVALIDATED_LINK"], ["Spec (www.w3.org)"])

    def test_github_only_entries_produce_no_flags(self) -> None:
        self.assertEqual(
            validator.entry_flags_for([(1, "Repo", "https://github.com/org/repo")]),
            {},
        )


class ExitCodeContractTests(unittest.TestCase):
    """Lock 0 clean / 1 findings / 2 could not run.

    Without a distinct 2, CPython's uncaught-exception exit code is 1, so a
    crashed checker is reported to CI as a failed check. These tests are the
    only thing preventing that collapse back into a binary.
    """

    def _run_link_checker(self, root: Path) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with patch.object(link_checker, "ROOT", root), redirect_stdout(out), redirect_stderr(err):
            return link_checker.main(), out.getvalue(), err.getvalue()

    def test_missing_required_input_is_reported_not_raised(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            present = Path(tmp) / "present.md"
            present.write_text("# ok\n", encoding="utf-8")
            missing = Path(tmp) / "absent.md"
            self.assertIsNone(
                validator.read_required_inputs((present,)),
                "readable inputs must not report a problem",
            )
            message = validator.read_required_inputs((present, missing))
            self.assertIsNotNone(message)
            assert message is not None
            self.assertIn("absent.md", message)

    def test_non_utf8_required_input_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "latin1.md"
            path.write_bytes("# caf\xe9\n".encode("latin-1"))
            message = validator.read_required_inputs((path,))
            self.assertIsNotNone(message, "undecodable input must be reported")
            assert message is not None
            self.assertIn("latin1.md", message)

    def test_validate_repos_exits_2_when_input_unreadable(self) -> None:
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "README.md"
            with (
                patch.object(validator, "README_PATH", missing),
                patch.object(sys, "argv", ["validate-repos.py"]),
                redirect_stdout(out),
            ):
                self.assertEqual(validator.main(), 2)
        self.assertIn("COULD NOT RUN", out.getvalue())
        self.assertIn("README.md", out.getvalue())

    def test_validate_repos_exits_2_for_baseline_audit(self) -> None:
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "advisory-baseline.json"
            with patch.object(validator, "BASELINE_PATH", missing), redirect_stdout(out):
                self.assertEqual(validator.run_baseline_audit(), 2)
        self.assertIn("COULD NOT RUN", out.getvalue())

    def test_baseline_audit_exits_2_when_api_metadata_is_incomplete(self) -> None:
        out = io.StringIO()
        with (
            patch.object(validator, "extract_repos", return_value={"org/repo"}),
            patch.object(
                validator,
                "load_advisory_baseline",
                return_value=({("LOW_STARS", "org/repo")}, []),
            ),
            patch.object(
                validator,
                "audit_low_stars",
                return_value=(
                    [],
                    [],
                    [],
                    [{"repo": "org/repo", "detail": "network unavailable"}],
                ),
            ),
            redirect_stdout(out),
        ):
            self.assertEqual(validator.run_baseline_audit(), 2)
        self.assertIn("COULD NOT RUN", out.getvalue())

    def test_link_checker_exits_0_when_clean(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("# a\n", encoding="utf-8")
            code, _out, err = self._run_link_checker(root)
        self.assertEqual(code, 0)
        self.assertEqual(err, "")

    def test_link_checker_skips_vcs_and_dependency_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in (root / ".git", root / "node_modules" / "pkg"):
                directory.mkdir(parents=True)
                (directory / "ignored.md").write_text("[gone](missing.md)\n", encoding="utf-8")
            code, _out, err = self._run_link_checker(root)
        self.assertEqual(code, 0)
        self.assertEqual(err, "")

    def test_link_checker_skips_non_relative_link_targets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text(
                "[a](url) [b](https://example.org) [c](//cdn.example/x) "
                "[d](#anchor) [e](mailto:help@example.org) [f](<https://example.org/x>)\n",
                encoding="utf-8",
            )
            code, _out, err = self._run_link_checker(root)
        self.assertEqual(code, 0)
        self.assertEqual(err, "")

    def test_link_checker_entry_point_exits_zero(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "check-markdown-links.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_link_checker_exits_1_for_a_broken_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("[gone](missing.md)\n", encoding="utf-8")
            code, _out, err = self._run_link_checker(root)
        self.assertEqual(code, 1, "a broken link is a finding, not a run failure")
        self.assertIn("missing.md", err)

    def test_link_checker_exits_2_for_undecodable_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("# fine\n", encoding="utf-8")
            (root / "b.md").write_bytes("# caf\xe9\n".encode("latin-1"))
            code, _out, err = self._run_link_checker(root)
        self.assertEqual(code, 2)
        self.assertIn("COULD NOT CHECK", err)
        self.assertIn("b.md", err)

    def test_link_checker_prefers_2_over_1_and_still_reports_findings(self) -> None:
        # An incomplete sweep must not be reported as a complete result, but the
        # findings it did reach have to stay visible in the same output.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("[gone](missing.md)\n", encoding="utf-8")
            (root / "b.md").write_bytes("# caf\xe9\n".encode("latin-1"))
            code, _out, err = self._run_link_checker(root)
        self.assertEqual(code, 2)
        self.assertIn("missing.md", err)
        self.assertIn("b.md", err)


class ValidateReposMainTests(unittest.TestCase):
    def test_invalid_cli_arguments_stop_before_network(self) -> None:
        for args in (["--unknown"], ["--pr-base"], ["--other", "value"]):
            with (
                self.subTest(args=args),
                patch.object(sys, "argv", ["validate-repos.py", *args]),
                patch.object(validator, "resolve_token") as resolve,
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(validator.main(), 2)
                self.assertIn("COULD NOT RUN", output.getvalue())
                resolve.assert_not_called()

    def _run_main(
        self,
        *,
        check_result: dict[str, object],
        exceptions: dict[str, set[str]] | None = None,
        baseline: set[tuple[str, str]] | None = None,
        bare: list[tuple[int, str]] | None = None,
        misordered: list[str] | None = None,
        entry_flags: dict[str, list[str]] | None = None,
        comparison: tuple[set[tuple[str, str]], set[tuple[str, str]], set[tuple[str, str]]] | None = None,
    ) -> tuple[int, str]:
        out = io.StringIO()
        with (
            patch.object(validator, "read_required_inputs", return_value=None),
            patch.object(validator, "extract_repos", return_value={"owner/repo"}),
            patch.object(validator, "load_exceptions", return_value=(exceptions or {}, [])),
            patch.object(validator, "load_advisory_baseline", return_value=(baseline or set(), [])),
            patch.object(validator, "resolve_token", return_value=None),
            patch.object(validator, "check_repo", return_value=check_result),
            patch.object(validator, "check_readme_descriptions", return_value=bare or []),
            patch.object(validator, "check_readme_ordering", return_value=misordered or []),
            patch.object(validator, "extract_entry_links", return_value=[]),
            patch.object(validator, "entry_flags_for", return_value=entry_flags or {}),
            patch.object(validator, "compare_advisories", wraps=validator.compare_advisories) as compare,
            patch.object(sys, "argv", ["validate-repos.py"]),
            redirect_stdout(out),
        ):
            if comparison is not None:
                compare.return_value = comparison
            return validator.main(), out.getvalue()

    def test_clean_run_returns_0_and_summarizes(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": [], "detail": ""}
        )
        self.assertEqual(code, 0)
        self.assertIn("0 hard failure(s), 0 new and 0 known advisory flag(s)", out)

    def test_hard_failure_returns_1_and_prints_detail(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": ["NOT_FOUND"], "detail": "404 missing"}
        )
        self.assertEqual(code, 1)
        self.assertIn("NOT_FOUND (1):", out)
        self.assertIn("owner/repo: 404 missing", out)
        self.assertIn("1 hard failure(s)", out)

    def test_accepted_exception_is_waived_and_counted(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": ["LOW_STARS"], "detail": ""},
            exceptions={"owner/repo": {"LOW_STARS"}},
        )
        self.assertEqual(code, 0)
        self.assertIn("ACCEPTED EXCEPTIONS: 1", out)
        self.assertNotIn("LOW_STARS (1):", out)

    def test_unknown_exception_repository_is_a_config_error(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": [], "detail": ""},
            exceptions={"other/repo": {"LOW_STARS"}},
        )
        self.assertEqual(code, 1)
        self.assertIn("CONFIG_ERROR (1):", out)
        self.assertIn("exception refers to an unlisted repository", out)

    def test_baseline_audit_flag_delegates_without_network(self) -> None:
        out = io.StringIO()
        with (
            patch.object(validator, "run_baseline_audit", return_value=0) as audit,
            patch.object(sys, "argv", ["validate-repos.py", "--baseline-audit"]),
            redirect_stdout(out),
        ):
            self.assertEqual(validator.main(), 0)
        audit.assert_called_once_with()

    def test_known_and_resolved_advisories_are_printed(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": [], "detail": ""},
            baseline={("NO_LICENSE", "owner/repo")},
            comparison=(
                {("LOW_STARS", "owner/repo"), ("LOW_STARS", "other/repo")},
                {("LOW_STARS", "owner/repo")},
                {("NO_LICENSE", "owner/repo")},
            ),
        )
        self.assertEqual(code, 0)
        self.assertIn("KNOWN ADVISORIES: 1", out)
        self.assertIn("RESOLVED ADVISORIES: 1", out)
        self.assertIn("NO_LICENSE: owner/repo", out)

    def test_full_scan_distinguishes_unlisted_from_improved_and_external(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": [], "detail": ""},
            baseline={("LOW_STARS", "removed/project"), ("LOW_STARS", "owner/repo"),
                      ("UNVALIDATED_LINK", "Standard (example.org)")},
        )
        self.assertEqual(code, 0)
        self.assertIn("UNLISTED (1,", out)
        self.assertIn("LOW_STARS: removed/project", out)
        self.assertIn("RESOLVED ADVISORIES: 2", out)
        resolved = out.split("RESOLVED ADVISORIES:")[1]
        self.assertNotIn("removed/project", resolved)
        self.assertIn("LOW_STARS: owner/repo", resolved)
        self.assertIn("Standard (example.org)", resolved)

    def test_unavailable_and_incomplete_checks_never_resolve_repository_flags(self) -> None:
        for error in ("NOT_FOUND", "NOT_PUBLIC", "ARCHIVED", "API_ERROR"):
            with self.subTest(error=error):
                code, out = self._run_main(
                    check_result={"repo": "owner/repo", "errors": [error], "detail": ""},
                    baseline={("LOW_STARS", "owner/repo")},
                )
                self.assertEqual(code, 1)
                self.assertNotIn("RESOLVED ADVISORIES", out)
                self.assertNotIn("UNLISTED", out)

    def test_hard_failure_without_detail_prints_no_detail_line(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": ["NOT_FOUND"], "detail": ""}
        )
        self.assertEqual(code, 1)
        self.assertNotIn("owner/repo:", out)

    def test_incomplete_metadata_skips_comparison_and_reports_new_advisories(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": ["API_ERROR"], "detail": "offline"},
            comparison=(set(), {("LOW_STARS", "owner/repo")}, set()),
        )
        self.assertEqual(code, 1)
        self.assertIn("ADVISORY COMPARISON INCOMPLETE", out)
        self.assertIn("resolution skipped; new advisories may be partial", out)
        self.assertIn("NEW_LOW_STARS (1):", out)

    def test_readme_quality_flags_are_reported(self) -> None:
        code, out = self._run_main(
            check_result={"repo": "owner/repo", "errors": [], "detail": ""},
            bare=[(3, "- [Bare](https://example.com)")],
            misordered=["Projects"],
            entry_flags={"UNVALIDATED_HOST": ["Spec (example.com)"]},
            comparison=(
                set(),
                {("BARE_ENTRY", "README.md:3"), ("UNVALIDATED_HOST", "Spec (example.com)")},
                set(),
            ),
        )
        self.assertEqual(code, 1, "a misordered section is a hard failure")
        self.assertIn("NEW_BARE_ENTRY (1):", out)
        self.assertIn("MISORDERED (1):", out)
        self.assertIn("NEW_UNVALIDATED_HOST (1):", out)

    def test_star_audit_skips_unlisted_and_checks_only_listed_projects(self) -> None:
        out = io.StringIO()
        with (
            patch.object(validator, "extract_repos", return_value={"owner/repo"}),
            patch.object(validator, "load_advisory_baseline", return_value=({
                ("LOW_STARS", "removed/project"), ("LOW_STARS", "owner/repo"),
                ("NO_LICENSE", "other/project"),
            }, [])),
            patch.object(validator, "resolve_token", return_value=None),
            patch.object(validator, "check_repo", return_value={
                "repo": "owner/repo", "stars": 2, "errors": ["LOW_STARS"],
            }) as check,
            redirect_stdout(out),
        ):
            self.assertEqual(validator.run_baseline_audit(), 0)
        check.assert_called_once()
        self.assertEqual(check.call_args.args[0], "owner/repo")
        self.assertIn("LOW_STARS: removed/project", out.getvalue())
        self.assertIn("0 resolved, 1 still below, 0 unavailable, 0 api error(s), 1 unlisted", out.getvalue())
        self.assertNotIn("other/project", out.getvalue())

    def test_star_audit_requires_readable_readme(self) -> None:
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(validator, "README_PATH", Path(tmp) / "missing.md"),
            patch.object(validator, "check_repo") as check,
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(validator.run_baseline_audit(), 2)
            check.assert_not_called()

    def test_baseline_audit_renders_every_result_section(self) -> None:
        out = io.StringIO()
        with (
            patch.object(validator, "extract_repos", return_value={"owner/repo"}),
            patch.object(validator, "read_required_inputs", return_value=None),
            patch.object(
                validator,
                "load_advisory_baseline",
                return_value=({("LOW_STARS", "owner/repo")}, []),
            ),
            patch.object(validator, "resolve_token", return_value=None),
            patch.object(
                validator,
                "audit_low_stars",
                return_value=(
                    [{"repo": "resolved/repo", "stars": 10}],
                    [{"repo": "below/repo", "stars": 2}],
                    [{"repo": "gone/repo", "reason": "archived"}],
                    [],
                ),
            ),
            redirect_stdout(out),
        ):
            code = validator.run_baseline_audit()
        self.assertEqual(code, 0)
        self.assertIn("RESOLVED (>= 5 stars, clear from baseline):", out.getvalue())
        self.assertIn("STILL BELOW 5 stars:", out.getvalue())
        self.assertIn("UNAVAILABLE (missing, non-public or archived; verify before clearing):", out.getvalue())
        self.assertIn(
            "SUMMARY: 1 resolved, 1 still below, 1 unavailable, 0 api error(s)",
            out.getvalue(),
        )

    def test_baseline_audit_config_error_returns_1(self) -> None:
        out = io.StringIO()
        with (
            patch.object(validator, "read_required_inputs", return_value=None),
            patch.object(
                validator,
                "load_advisory_baseline",
                return_value=(set(), ["baseline is malformed"]),
            ),
            redirect_stdout(out),
        ):
            self.assertEqual(validator.run_baseline_audit(), 1)
        self.assertIn("baseline is malformed", out.getvalue())


# The trailing `# v7.0.1` is required by this repository's PINNED pattern,
# not by GitHub. Without it the reporter prints "No pinned actions found." and
# exits 0, so the row-expecting tests below fail on their assertions rather
# than on a reporter error. Keep the comment so the parse path stays exercised.
PINNED_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"
PINNED_WORKFLOW = (
    "name: Validate\n"
    "on: push\n"
    "jobs:\n"
    "  build:\n"
    "    runs-on: ubuntu-latest\n"
    "    steps:\n"
    f"      - uses: actions/checkout@{PINNED_SHA} # v7.0.1\n"
)
PINNED_LINE = next(
    number
    for number, line in enumerate(PINNED_WORKFLOW.splitlines(), 1)
    if "uses:" in line
)


class ActionFreshnessReportTests(unittest.TestCase):
    """Cover the Action-SHA freshness reporter.

    This was the only script in `.github/scripts/` with no test binding, so a
    change to its tag resolution could only surface as a quietly wrong weekly
    report rather than as a failure.
    """

    def _write_workflow(self, root: Path, name: str, body: str) -> Path:
        workflow = root / ".github" / "workflows" / name
        workflow.parent.mkdir(parents=True, exist_ok=True)
        workflow.write_text(body, encoding="utf-8")
        return workflow

    def _run_main(self, root: Path, latest: object) -> tuple[int, str]:
        """Run main() against a temporary root; pass an exception as `latest`
        to simulate a lookup that fails for a transient reason.
        """
        out = io.StringIO()
        with (
            patch.object(freshness_reporter, "REPO_ROOT", root),
            patch.object(freshness_reporter, "resolve_token", return_value="t"),
            patch.object(freshness_reporter, "latest_sha") as latest_sha,
            patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}),
            redirect_stdout(out),
        ):
            if isinstance(latest, BaseException):
                latest_sha.side_effect = latest
            else:
                latest_sha.return_value = latest
            return freshness_reporter.main(), out.getvalue()

    def test_latest_sha_resolves_a_lightweight_tag_in_one_call(self) -> None:
        with patch.object(freshness_reporter, "fetch_json") as fetch:
            fetch.return_value = {"object": {"type": "commit", "sha": "a" * 40}}
            self.assertEqual(
                freshness_reporter.latest_sha("actions/checkout", "7", "t"),
                "a" * 40,
            )
        fetch.assert_called_once_with(
            "https://api.github.com/repos/actions/checkout/git/ref/tags/v7",
            token="t",
            timeout=20,
        )

    def test_latest_sha_follows_an_annotated_tag_to_its_commit(self) -> None:
        with patch.object(freshness_reporter, "fetch_json") as fetch:
            fetch.side_effect = [
                {"object": {"type": "tag", "sha": "b" * 40}},
                {"object": {"type": "commit", "sha": "c" * 40}},
            ]
            self.assertEqual(
                freshness_reporter.latest_sha("actions/setup-node", "7", "t"),
                "c" * 40,
            )
        self.assertEqual(
            fetch.call_args_list,
            [
                call(
                    "https://api.github.com/repos/actions/setup-node/git/ref/tags/v7",
                    token="t",
                    timeout=20,
                ),
                call(
                    f"https://api.github.com/repos/actions/setup-node/git/tags/{'b' * 40}",
                    token="t",
                    timeout=20,
                ),
            ],
        )

    def test_latest_sha_rejects_an_unexpected_tag_object_type(self) -> None:
        with patch.object(freshness_reporter, "fetch_json") as fetch:
            fetch.return_value = {"object": {"type": "tree", "sha": "d" * 40}}
            with self.assertRaises(ValueError):
                freshness_reporter.latest_sha("owner/action", "1", "t")

    def test_latest_sha_rejects_a_tag_that_does_not_resolve_to_a_commit(self) -> None:
        with patch.object(freshness_reporter, "fetch_json") as fetch:
            fetch.side_effect = [
                {"object": {"type": "tag", "sha": "b" * 40}},
                {"object": {"type": "tree", "sha": "e" * 40}},
            ]
            with self.assertRaises(ValueError):
                freshness_reporter.latest_sha("owner/action", "1", "t")

    def test_main_reports_a_current_pin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_workflow(root, "validate.yml", PINNED_WORKFLOW)
            code, out = self._run_main(root, PINNED_SHA)
        self.assertEqual(code, 0)
        self.assertIn("current", out)
        self.assertIn("actions/checkout", out)
        self.assertIn("| `v7` |", out)
        self.assertIn(f"validate.yml:{PINNED_LINE}", out)

    def test_main_reports_a_stale_pin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_workflow(root, "validate.yml", PINNED_WORKFLOW)
            code, out = self._run_main(root, "2" * 40)
        self.assertEqual(code, 0, "a stale pin is a review signal, never a failure")
        self.assertIn("update available", out)

    def test_main_reports_unknown_for_every_lookup_failure_it_catches(self) -> None:
        for error in (OSError("rate limited"), KeyError("object"), ValueError("bad tag")):
            with self.subTest(error=type(error).__name__), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self._write_workflow(root, "validate.yml", PINNED_WORKFLOW)
                code, out = self._run_main(root, error)
                self.assertEqual(code, 0)
                self.assertIn("unknown", out)

    def test_main_says_so_when_no_action_is_pinned(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_workflow(root, "validate.yml", "jobs:\n  build:\n    runs-on: ubuntu-latest\n")
            code, out = self._run_main(root, PINNED_SHA)
        self.assertEqual(code, 0)
        self.assertIn("No pinned actions found.", out)

    def test_main_ignores_pins_that_are_not_action_step_lines(self) -> None:
        workflow = (
            "jobs:\n"
            "  build:\n"
            "    runs-on: ubuntu-latest\n"
            "    steps:\n"
            f"      # - uses: actions/checkout@{PINNED_SHA} # v7.0.1\n"
            f'      - run: echo "uses: actions/checkout@{PINNED_SHA} # v7.0.1"\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_workflow(root, "validate.yml", workflow)
            code, out = self._run_main(root, PINNED_SHA)
        self.assertEqual(code, 0)
        self.assertIn("No pinned actions found.", out)

    def test_main_writes_the_step_summary_when_the_variable_is_set(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_workflow(root, "validate.yml", PINNED_WORKFLOW)
            summary = root / "summary.md"
            out = io.StringIO()
            with (
                patch.object(freshness_reporter, "REPO_ROOT", root),
                patch.object(freshness_reporter, "resolve_token", return_value="t"),
                patch.object(freshness_reporter, "latest_sha", return_value=PINNED_SHA),
                patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}),
                redirect_stdout(out),
            ):
                self.assertEqual(freshness_reporter.main(), 0)
            self.assertIn("actions/checkout", summary.read_text(encoding="utf-8"))

    def test_main_reports_an_unreadable_workflow_instead_of_crashing(self) -> None:
        # An undecodable workflow is environmental, not a stale pin. It must
        # not escape as an uncaught exception, because that would exit 1 and
        # turn a partial report into a red weekly job with no explanation.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = self._write_workflow(root, "validate.yml", PINNED_WORKFLOW)
            workflow.write_bytes(b"uses: \xff\xfe not utf-8\n")
            self._write_workflow(root, "other.yml", PINNED_WORKFLOW)
            code, out = self._run_main(root, PINNED_SHA)
        self.assertEqual(code, 2, "an incomplete run must be distinguishable from a finding")
        self.assertIn("COULD NOT CHECK", out)
        self.assertIn("other.yml", out, "the readable workflow is still reported")

    def test_main_says_so_when_every_workflow_is_unreadable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = self._write_workflow(root, "validate.yml", PINNED_WORKFLOW)
            workflow.write_bytes(b"uses: \xff\xfe not utf-8\n")
            code, out = self._run_main(root, PINNED_SHA)
        self.assertEqual(code, 2)
        self.assertIn("No pinned actions could be read.", out)
        self.assertIn("COULD NOT CHECK", out)


class ScriptInventoryTests(unittest.TestCase):
    # `documented` is a set, so a duplicate backticked path is harmless. The
    # failure mode this test catches is a path naming a script that is not on
    # disk (or a script with no row), which is what keeps the inventory honest.
    def test_every_script_has_an_inventory_row(self) -> None:
        guide = SCRIPTS_DIR.parent.parent / "docs" / "MAINTENANCE.md"
        documented = set(re.findall(r"`\.github/scripts/([^`]+)`", guide.read_text(encoding="utf-8")))
        on_disk = {path.name for path in SCRIPTS_DIR.glob("*.py")}
        self.assertEqual(
            on_disk,
            documented,
            "The maintenance guide's file inventory is out of sync with "
            ".github/scripts/. Add or remove a row there. On disk: "
            f"{sorted(on_disk)}. Documented: {sorted(documented)}.",
        )


if __name__ == "__main__":
    unittest.main()
