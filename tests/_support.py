from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

SCRIPTS_DIR = Path(__file__).parents[1] / ".github" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))


def load_script(filename: str) -> ModuleType:
    path = SCRIPTS_DIR / filename
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    if spec is None or spec.loader is None:
        raise ImportError(filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gh_api = importlib.import_module("gh_api")
pr_scope = importlib.import_module("pr_scope")
validator = load_script("validate-repos.py")
settings_verifier = load_script("verify-repository-settings.py")
link_reporter = load_script("report-external-links.py")
triage_reporter = load_script("report-advisory-triage.py")
link_checker = load_script("check-markdown-links.py")
freshness_reporter = load_script("report-action-freshness.py")
