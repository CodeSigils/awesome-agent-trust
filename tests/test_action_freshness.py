from __future__ import annotations

import io
import os
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import call, patch

from _support import SCRIPTS_DIR, freshness_reporter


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

    def test_malformed_tag_responses_do_not_suggest_an_update(self) -> None:
        annotated = {"object": {"type": "tag", "sha": "a" * 40}}
        for responses in (
            [[]],
            [{"object": None}],
            [{"object": {}}],
            [{"object": {"type": "commit", "sha": ""}}],
            [annotated, {"object": {"type": "commit", "sha": None}}],
            [annotated, annotated],
        ):
            with (
                self.subTest(responses=responses),
                patch.object(freshness_reporter, "fetch_json", side_effect=responses),
                self.assertRaises(ValueError),
            ):
                freshness_reporter.latest_sha("owner/action", "1", "t")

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


if __name__ == "__main__":
    unittest.main()
