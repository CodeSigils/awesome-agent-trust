#!/usr/bin/env python3
"""Verify the repository's protected-branch settings without changing them."""

from __future__ import annotations

import sys
from typing import Any
from urllib.error import HTTPError, URLError

from gh_api import fetch_json, mask_token, resolve_token

REPOSITORY = "CodeSigils/awesome-agent-trust"
BRANCH = "main"
REQUIRED_CHECKS = {"awesome-lint", "validate-repos", "secret-scan"}


def evaluate_protection(protection: dict[str, Any]) -> list[str]:
    """Return human-readable drift from the repository's required protection."""
    errors: list[str] = []
    checks = protection.get("required_status_checks", {})
    contexts = checks.get("contexts", []) if isinstance(checks, dict) else []
    if (not isinstance(contexts, list) or not all(isinstance(item, str) for item in contexts)
            or set(contexts) != REQUIRED_CHECKS):
        found = ", ".join(sorted(str(context) for context in contexts)) if isinstance(contexts, list) else "invalid value"
        expected = ", ".join(sorted(REQUIRED_CHECKS))
        errors.append(f"required checks differ (expected: {expected}; found: {found})")
    if not isinstance(checks, dict) or checks.get("strict") is not False:
        errors.append("required checks must not require up-to-date branches (strict status checks must be disabled)")

    for field, message in (
        ("enforce_admins", "branch protection must apply to administrators"),
        ("required_linear_history", "linear history must be required"),
        ("required_conversation_resolution", "review conversations must be resolved"),
    ):
        setting = protection.get(field)
        if not isinstance(setting, dict) or setting.get("enabled") is not True:
            errors.append(message)
    return errors


def main() -> int:
    token = resolve_token()
    if not token:
        print("ERROR: authenticate with gh auth login or provide GH_TOKEN/GITHUB_TOKEN; no token is stored by this script.")
        return 2
    url = f"https://api.github.com/repos/{REPOSITORY}/branches/{BRANCH}/protection"
    try:
        protection = fetch_json(url, token=token)
    except HTTPError as exc:
        print(mask_token(f"ERROR: GitHub returned HTTP {exc.code}; the token needs repository administration read access.", token))
        return 2
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        print(mask_token(f"ERROR: unable to read branch protection: {exc}", token))
        return 2

    if not isinstance(protection, dict):
        print("ERROR: expected a branch protection object from GitHub.")
        return 2
    errors = evaluate_protection(protection)
    if errors:
        print("SETTINGS DRIFT:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PASS: main requires awesome-lint, validate-repos, secret-scan, linear history and resolved conversations. "
          "Administrators are included and strict status checks are disabled.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
