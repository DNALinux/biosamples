"""Path configuration for the biosamples service."""

from __future__ import annotations

import os
from pathlib import Path

# Top-level directories that are not part of the corpus (kept for legacy callers).
NON_CORPUS_DIRS = {
    ".git",
    ".github",
    ".claude",
    "src",
    "scripts",
    "skill",
    "tests",
    "catalog",
    "app",
    "docs",
    "__pycache__",
}


def repo_root() -> Path:
    """Return the repository root.

    Source layout: <repo>/app/src/biosamples/config.py, so the repo root is three
    levels above the package directory. Installed/container layouts fall back to cwd
    (the container working directory holds README.md and the app/ directory).
    """
    here = Path(__file__).resolve()
    candidate = here.parents[3]
    if (candidate / "formats" / "fastq" / "README.md").exists() or \
            ((candidate / "app" / "pyproject.toml").exists() and (candidate / "README.md").exists()):
        return candidate
    cwd = Path.cwd()
    if (cwd / "formats" / "fastq" / "README.md").exists():
        return cwd
    if (cwd / "README.md").exists() and (cwd / "app").is_dir():
        return cwd
    if (cwd / "pyproject.toml").exists() and (cwd / "src").is_dir():
        return cwd.parent
    if (candidate / "formats").is_dir():
        return candidate
    return candidate


def corpus_root() -> Path:
    env = os.environ.get("BIOSAMPLES_CORPUS")
    if env:
        return Path(env)
    container = Path("/srv/biosamples/corpus")
    if container.exists():
        return container
    return repo_root() / "formats"


def catalog_path() -> Path:
    env = os.environ.get("BIOSAMPLES_CATALOG")
    if env:
        return Path(env)
    container = Path("/srv/biosamples/catalog/catalog.json")
    if container.exists():
        return container
    return repo_root() / "app" / "catalog" / "catalog.json"


def work_dir() -> Path:
    """Writable directory for uploads and exported fixtures."""
    env = os.environ.get("BIOSAMPLES_WORK")
    if env:
        return Path(env)
    if Path("/work").is_dir():
        return Path("/work")
    return Path.cwd() / ".biosamples-work"


def skill_root() -> Path:
    env = os.environ.get("BIOSAMPLES_SKILL")
    if env:
        return Path(env)
    candidate = repo_root() / "app" / "skill" / "biosamples"
    if candidate.exists():
        return candidate
    return Path(__file__).resolve().parent / "skill" / "biosamples"
