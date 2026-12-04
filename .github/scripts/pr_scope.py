from __future__ import annotations

import re
import subprocess
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urlsplit

GITHUB_URL = re.compile(r"https://github\.com/[^)\s]+")
ENTRY = re.compile(r"^\s*- \[[^]]+\]\(https://github\.com/[^)\s]+\)")


class ScopeError(Exception):
    pass


def repositories_from_urls(urls: Iterable[str]) -> set[str]:
    repos: set[str] = set()
    for url in urls:
        parts = urlsplit(url.rstrip(".,)")).path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] and parts[1]:
            repos.add(f"{parts[0]}/{parts[1]}")
    return repos


def read_base_readme(root: Path, base_sha: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{40}", base_sha):
        raise ScopeError("PR base must be a full lowercase commit SHA")
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "show", f"{base_sha}:README.md"],
            capture_output=True, text=True, encoding="utf-8", check=True, timeout=30,
        )
    except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
        raise ScopeError(f"cannot read README.md at PR base {base_sha}: {exc}") from exc
    return result.stdout


def changed_repositories(base: str, current: str) -> set[str]:
    base_urls = set(GITHUB_URL.findall(base))
    changed_urls = set(GITHUB_URL.findall(current)) - base_urls
    base_entries = {line.strip() for line in base.splitlines() if ENTRY.match(line)}
    for line in current.splitlines():
        if ENTRY.match(line) and line.strip() not in base_entries:
            changed_urls.update(GITHUB_URL.findall(line))
    return repositories_from_urls(changed_urls)
