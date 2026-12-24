import json
import os
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CORPUS = REPO / "formats"


@pytest.fixture(scope="session", autouse=True)
def ensure_catalog():
    from biosamples import config
    if not config.catalog_path().exists():
        from biosamples.build import build_catalog, write_catalog
        write_catalog(build_catalog(CORPUS), config.catalog_path())


@pytest.fixture()
def workdir(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOSAMPLES_WORK", str(tmp_path))
    return tmp_path


@pytest.fixture(scope="session")
def catalog_data():
    from biosamples.catalog import load_catalog
    return load_catalog()
