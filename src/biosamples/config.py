"""Path configuration for the biosamples service."""

from __future__ import annotations

import os
from pathlib import Path

# Top-level directories that are part of the service/repo, not the corpus.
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
    """Return the checkout root if running from a source tree, else cwd."""
    here = Path(__file__).resolve()
    # src/biosamples/config.py -> repo root is three levels up
    candidate = here.parents[2]
    if (candidate / "fastq" / "README.md").exists():
        return candidate
    cwd = Path.cwd()
    if (cwd / "fastq" / "README.md").exists():
        return cwd
    return candidate


def corpus_root() -> Path:
    env = os.environ.get("BIOSAMPLES_CORPUS")
    if env:
        return Path(env)
    container = Path("/srv/biosamples/corpus")
    if container.exists():
        return container
    return repo_root()


def catalog_path() -> Path:
    env = os.environ.get("BIOSAMPLES_CATALOG")
    if env:
        return Path(env)
    container = Path("/srv/biosamples/catalog/catalog.json")
    if container.exists():
        return container
    return repo_root() / "catalog" / "catalog.json"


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
    candidate = repo_root() / "skill" / "biosamples"
    if candidate.exists():
        return candidate
    return Path(__file__).resolve().parent / "skill" / "biosamples"
