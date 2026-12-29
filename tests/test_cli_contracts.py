from __future__ import annotations

import io
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from _support import SCRIPTS_DIR, link_checker, validator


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
