from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from _support import validator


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

    def test_license_detection_distinguishes_noassertion_from_absence(self) -> None:
        for license_info, expected in (
            (None, ["NO_LICENSE"]),
            ({}, ["NO_LICENSE"]),
            ({"spdx_id": "NOASSERTION"}, ["UNKNOWN_LICENSE"]),
            ({"spdx_id": "MIT"}, []),
        ):
            data = dict(self.public_metadata(), license=license_info, pushed_at=None)
            with self.subTest(license=license_info), patch.object(validator, "fetch_json", return_value=data):
                self.assertEqual(validator.check_repo("org/repo")["errors"], expected)

    def test_nullable_and_blank_spdx_ids_need_manual_review(self) -> None:
        for identifier in (None, "", "  ", " NOASSERTION "):
            data = dict(self.public_metadata(), license={"key": "other", "spdx_id": identifier}, pushed_at=None)
            with self.subTest(identifier=identifier), patch.object(validator, "fetch_json", return_value=data):
                self.assertEqual(validator.check_repo("org/repo")["errors"], ["UNKNOWN_LICENSE"])

    def test_malformed_spdx_field_fails_before_scoring(self) -> None:
        for license_info in ({"key": "other"}, {"spdx_id": 42}, {"spdx_id": False}, {"spdx_id": []}):
            data = dict(self.public_metadata(), license=license_info, stargazers_count=0, pushed_at=None)
            with self.subTest(license_info=license_info), patch.object(validator, "fetch_json", return_value=data):
                result = validator.check_repo("org/repo")
                self.assertEqual(result["errors"], ["API_ERROR"])
                self.assertIn("license.spdx_id", result["detail"])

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
                now=datetime(2026, 10, 1, tzinfo=UTC),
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
        now = datetime(2026, 1, 2, tzinfo=UTC)
        with patch.object(validator, "fetch_json", return_value=metadata):
            result = validator.check_repo("owner/repo", now=now)
        self.assertEqual(
            set(result["errors"]),
            {"ARCHIVED", "NO_LICENSE", "WEAK_DESC", "LOW_STARS", "INACTIVE"},
        )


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
                "- [Repo](https://github.com/org/repo) - Description.\n"
                "- [Site](https://example.org/docs)\n"
                "- [Anchor](#agent-identity--cryptographic-identity)\n"
                "* [Star](https://example.org/star)\n"
                "[No bullet](https://example.org/nobullet)\n"
                "- Not a link\n"
                "\n"
                "## Section\n",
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

    def test_unknown_license_is_nonblocking_and_has_its_own_baseline(self) -> None:
        for baseline, expected in (
            (set(), "1 new and 0 known"),
            ({("UNKNOWN_LICENSE", "Owner/Repo")}, "0 new and 1 known"),
        ):
            with self.subTest(baseline=baseline):
                code, out = self._run_main(
                    check_result={"repo": "owner/repo", "errors": ["UNKNOWN_LICENSE"], "detail": ""},
                    exceptions={"owner/repo": {"NO_LICENSE"}},
                    baseline=baseline,
                )
                self.assertEqual(code, 0)
                self.assertIn(f"0 hard failure(s), {expected} advisory flag(s)", out)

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


if __name__ == "__main__":
    unittest.main()
