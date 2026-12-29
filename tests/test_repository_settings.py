from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from typing import ClassVar
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from _support import settings_verifier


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


if __name__ == "__main__":
    unittest.main()
