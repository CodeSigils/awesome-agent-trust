from __future__ import annotations

import re
import subprocess
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urlsplit

GITHUB_URL = re.compile(r"https?://github\.com/[^)\s]+", re.IGNORECASE)
ENTRY = re.compile(r"^\s*- \[[^]]+\]\(https?://github\.com/[^)\s]*\)", re.IGNORECASE)
CONTRIBUTORS = "/codesigils/awesome-agent-trust/graphs/contributors"


class ScopeError(Exception):
    pass


def github_repository(url: str) -> str | None:
    parsed = urlsplit(url.rstrip(".,)"))
    if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != "github.com":
        return None
    parts = parsed.path.removeprefix("/").split("/")
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return None
    return f"{parts[0]}/{parts[1]}"


def project_urls(text: str) -> set[str]:
    return {
        url
        for line in text.splitlines()
        for url in GITHUB_URL.findall(line)
        if ENTRY.match(line) or urlsplit(url).path.rstrip("/").lower() != CONTRIBUTORS
    }


def repositories_from_urls(urls: Iterable[str]) -> set[str]:
    names: dict[str, str] = {}
    for url in sorted(urls):
        if repo := github_repository(url):
            names.setdefault(repo.casefold(), repo)
    return set(names.values())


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
    changed_urls = project_urls(current) - project_urls(base)
    base_entries = {line.strip() for line in base.splitlines() if ENTRY.match(line)}
    for line in current.splitlines():
        if ENTRY.match(line) and line.strip() not in base_entries:
            changed_urls.update(GITHUB_URL.findall(line))
    return repositories_from_urls(changed_urls)
