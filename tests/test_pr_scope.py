from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).parents[1] / ".github" / "scripts"
sys.path.insert(0, str(SCRIPTS))
PR_SPEC = importlib.util.spec_from_file_location("pr_scope", SCRIPTS / "pr_scope.py")
assert PR_SPEC and PR_SPEC.loader
pr_scope = importlib.util.module_from_spec(PR_SPEC)
sys.modules["pr_scope"] = pr_scope
PR_SPEC.loader.exec_module(pr_scope)

SPEC = importlib.util.spec_from_file_location("pr_scope_validator", SCRIPTS / "validate-repos.py")
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ChangedRepositoryTests(unittest.TestCase):
    def test_case_variants_share_one_lookup_and_retain_a_display_spelling(self) -> None:
        urls = ["https://github.com/Acme/Tool", "https://github.com/acme/tool"]
        self.assertEqual(pr_scope.repositories_from_urls(urls), {"Acme/Tool"})

    def test_full_and_changed_scope_agree_on_github_links(self) -> None:
        graph = "https://github.com/CodeSigils/awesome-agent-trust/graphs/contributors"
        base = f"See [contributors]({graph}).\n"
        current = (
            base + "- [One](http://GitHub.com/Acme/One) - Updated.\n"
            "- [Two](HTTPS://GITHUB.COM/Acme/Two#readme) - New.\n"
            "[Docs](https://github.com/Acme/Other/tree/main)\n"
        )
        expected = {"Acme/One", "Acme/Two", "Acme/Other"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "README.md"
            path.write_text(current, encoding="utf-8")
            self.assertEqual(validator.extract_repos(path), expected)
            entries = validator.extract_entry_links(path)
            self.assertEqual([name for _, name, _ in entries], ["One", "Two"])
            self.assertEqual(validator.entry_flags_for(entries), {})
        self.assertEqual(pr_scope.changed_repositories("", current), expected)
        edited = current.replace("Updated", "Changed")
        self.assertEqual(pr_scope.changed_repositories(current, edited), {"Acme/One"})
        self.assertEqual(
            pr_scope.changed_repositories("", f"- [List]({graph}) - Entry."),
            {"CodeSigils/awesome-agent-trust"},
        )

    def test_unsupported_destinations_are_visible_to_reviewers(self) -> None:
        for url in (
            "https://github.com/org", "http://github.com/org//file", "https://github.com/",
            "https://github.com.example.org/org/project", "https://github.com:443/org/project",
            "https://[invalid",
        ):
            with self.subTest(url=url):
                self.assertEqual(pr_scope.changed_repositories("", f"- [Bad]({url}) - Example."), set())
                self.assertIn("UNVALIDATED_LINK", validator.entry_flags_for([(1, "Bad", url)]))

    def test_fragment_and_query_do_not_change_repository_identity(self) -> None:
        base = "- [RFCs](https://github.com/capiscio/capiscio-rfcs) - RFCs.\n"
        for suffix in ("#readme", "?tab=readme-ov-file", "/?tab=readme-ov-file#readme"):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory() as directory:
                current = base.replace("capiscio-rfcs)", f"capiscio-rfcs{suffix})")
                readme = Path(directory) / "README.md"
                readme.write_text(current, encoding="utf-8")
                self.assertEqual(validator.extract_repos(readme), {"capiscio/capiscio-rfcs"})
                self.assertEqual(pr_scope.changed_repositories(base, current), {"capiscio/capiscio-rfcs"})

    def test_selects_added_and_edited_entries_but_not_unchanged_or_removed(self) -> None:
        base = (
            "- [Old](https://github.com/acme/old) - Existing.\n"
            "- [Edit](https://github.com/acme/edit) - Before.\n"
            "- [Removed](https://github.com/acme/removed) - Removed.\n"
        )
        current = (
            "- [Old](https://github.com/acme/old) - Existing.\n"
            "- [Edit](https://github.com/acme/edit) - After.\n"
            "- [New](https://github.com/acme/new) - New.\n"
        )
        self.assertEqual(pr_scope.changed_repositories(base, current), {"acme/edit", "acme/new"})

    def test_selects_new_non_entry_and_changed_github_url(self) -> None:
        base = "[doc](https://github.com/acme/repo/blob/main/old.md)\n"
        current = "[doc](https://github.com/acme/repo/blob/main/new.md)\n"
        self.assertEqual(pr_scope.changed_repositories(base, current), {"acme/repo"})

    def test_missing_base_fails_closed(self) -> None:
        with self.assertRaises(pr_scope.ScopeError):
            pr_scope.read_base_readme(Path("/nonexistent"), "0" * 40)

    def test_base_read_uses_committed_snapshot_not_worktree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "README.md").write_text("base content\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "README.md"], check=True)
            subprocess.run(
                ["git", "-C", str(root), "-c", "user.name=Fixture",
                 "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false",
                 "commit", "-q", "-m", "Fixture"], check=True,
            )
            sha = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
            (root / "README.md").write_text("changed content\n", encoding="utf-8")
            self.assertEqual(pr_scope.read_base_readme(root, sha), "base content\n")

    def test_malformed_base_sha_is_rejected(self) -> None:
        with self.assertRaises(pr_scope.ScopeError):
            pr_scope.read_base_readme(Path.cwd(), "HEAD")


class ScopedValidatorTests(unittest.TestCase):
    def test_fragment_preserves_listed_exception_in_full_and_pr_scans(self) -> None:
        original = "## Projects\n- [RFCs](https://github.com/acme/rfcs) - RFCs.\n"
        updated = original.replace("acme/rfcs)", "ACME/Rfcs#readme)")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            readme = root / "README.md"
            exceptions = root / "exceptions.json"
            baseline = root / "baseline.json"
            readme.write_text(updated, encoding="utf-8")
            exceptions.write_text(json.dumps({"exceptions": [{
                "repo": "Acme/RFCs", "checks": ["NO_LICENSE"],
                "reason": "A standards document with reviewed licensing.",
                "review_after": "9999-12-31",
            }]}), encoding="utf-8")
            baseline.write_text(json.dumps({"reviewed": "2026-01-01", "advisories": {}}), encoding="utf-8")
            for arguments in ([], ["--pr-base", "a" * 40]):
                output = io.StringIO()
                with (
                    self.subTest(arguments=arguments),
                    patch.object(validator, "README_PATH", readme),
                    patch.object(validator, "EXCEPTIONS_PATH", exceptions),
                    patch.object(validator, "BASELINE_PATH", baseline),
                    patch.object(pr_scope, "read_base_readme", return_value=original),
                    patch.object(validator, "resolve_token", return_value=None),
                    patch.object(validator, "check_repo", side_effect=lambda repo, **_: {
                        "repo": repo, "errors": ["NO_LICENSE"], "detail": "",
                    }),
                    patch.object(sys, "argv", ["validate-repos.py", *arguments]),
                    redirect_stdout(output),
                ):
                    self.assertEqual(validator.main(), 0, output.getvalue())
                    self.assertIn("ACCEPTED EXCEPTIONS: 1", output.getvalue())
                    self.assertNotIn("exception refers to an unlisted repository", output.getvalue())

    def run_scoped(self, new_errors: list[str], *, base_available: bool = True) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            readme = root / "README.md"
            exceptions = root / "exceptions.json"
            baseline = root / "baseline.json"
            readme.write_text(
                "## Projects\n- [New](https://github.com/acme/new) - New.\n"
                "- [Old](https://github.com/acme/old) - Old.\n", encoding="utf-8"
            )
            exceptions.write_text(json.dumps({"exceptions": []}), encoding="utf-8")
            baseline.write_text(json.dumps({"reviewed": "2026-01-01", "advisories": {
                "LOW_STARS": ["other/removed"],
            }}), encoding="utf-8")
            base = "## Projects\n- [Old](https://github.com/acme/old) - Old.\n"
            def result(repo: str, **_kwargs: str) -> dict[str, object]:
                return {"repo": repo, "errors": new_errors if repo == "acme/new" else ["NOT_FOUND"], "detail": ""}
            output = io.StringIO()
            base_result = base if base_available else pr_scope.ScopeError("base unavailable")
            with (
                patch.object(validator, "README_PATH", readme),
                patch.object(validator, "EXCEPTIONS_PATH", exceptions),
                patch.object(validator, "BASELINE_PATH", baseline),
                patch.object(pr_scope, "read_base_readme", side_effect=base_result if not base_available else None,
                             return_value=base if base_available else None),
                patch.object(validator, "resolve_token", return_value=None),
                patch.object(validator, "check_repo", side_effect=result),
                patch.object(sys, "argv", ["validate-repos.py", "--pr-base", "a" * 40]),
                redirect_stdout(output),
            ):
                return validator.main(), output.getvalue()

    def test_unrelated_missing_repo_does_not_block_new_valid_entry(self) -> None:
        code, output = self.run_scoped([])
        self.assertEqual(code, 0, output)
        self.assertNotIn("acme/old", output)
        self.assertNotIn("RESOLVED ADVISORIES", output)
        self.assertNotIn("UNLISTED", output)

    def test_missing_new_repo_and_api_error_fail(self) -> None:
        for error in ("NOT_FOUND", "API_ERROR"):
            with self.subTest(error=error):
                code, output = self.run_scoped([error])
                self.assertNotEqual(code, 0, output)
                self.assertIn(error, output)

    def test_unavailable_base_cannot_pass(self) -> None:
        code, output = self.run_scoped([], base_available=False)
        self.assertEqual(code, 2, output)
        self.assertIn("COULD NOT RUN", output)
