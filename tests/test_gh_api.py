from __future__ import annotations

import os
import unittest
from typing import Self
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from _support import gh_api, validator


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
        with (
            patch.object(gh_api, "urlopen", side_effect=URLError("offline")) as fake,
            self.assertRaises(URLError),
        ):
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


if __name__ == "__main__":
    unittest.main()
