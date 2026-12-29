from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import patch

from _support import SCRIPTS_DIR, triage_reporter, validator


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


if __name__ == "__main__":
    unittest.main()
