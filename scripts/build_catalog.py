#!/usr/bin/env python3
"""Thin wrapper around biosamples.build.main."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from biosamples.build import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
