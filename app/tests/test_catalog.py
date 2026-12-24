import hashlib
import json
import os
from pathlib import Path

import pytest

from biosamples import catalog, config


def test_catalog_counts_and_structure(catalog_data):
    fm = catalog_data["formats"]
    assert len(fm) == 106
    assert catalog_data["stats"]["formats"] == 106
    assert catalog_data["stats"]["files"] == sum(len(f["files"]) for f in fm)
    for f in fm:
        assert f["slug"] == f["readme_path"].split("/")[0]
        assert f["title"], f["slug"]
        assert f["summary"], f["slug"]
        assert f["sections"]["format"], f["slug"]
        assert f["sections"]["sources"], f["slug"]
        assert f["sources"], f["slug"]
        assert f["provenance"], f["slug"]
        assert f["files"], f["slug"]


def test_catalog_files_match_disk(catalog_data):
    root = Path(catalog_data["_root"])
    for f in catalog_data["formats"]:
        folder = root / f["slug"]
        disk = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and p.name != "README.md"}
        listed = {x["path"] for x in f["files"]}
        assert listed == disk, (f["slug"], listed ^ disk)
        for item in f["files"]:
            p = folder / item["path"]
            assert p.stat().st_size == item["size"]
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            assert h == item["sha256"]


def test_known_quirks_recorded(catalog_data):
    fm = catalog.format_map(catalog_data)
    assert any("Git LFS pointer" in w for w in fm["fasta"]["warnings"])
    assert "tricky.fastq" in {x["path"] for x in fm["fastq"]["files"]}
    # uniprot uses a differently named format section, still captured
    assert fm["uniprot"]["sections"]["format"].startswith("## The flat file")


def test_search_and_get(catalog_data):
    res = catalog.search_formats("Phred quality")
    assert res
    assert any(r["slug"] in ("fastq", "qual") for r in res[:3])
    assert "fastq" in [r["slug"] for r in catalog.search_formats("solexa encoding", limit=50)]
    assert catalog.get_format("fastq")["title"] == "FASTQ"
    with pytest.raises(catalog.CatalogError):
        catalog.get_format("no-such-format")


def test_list_formats_filter():
    res = catalog.list_formats(query="newick")
    assert res and any(r["slug"] == "newick" for r in res)


def test_skill_references_complete(catalog_data):
    skill = config.skill_root()
    assert skill == config.repo_root() / "app" / "skill" / "biosamples"
    index = (skill / "references" / "format-index.md").read_text(encoding="utf-8")
    assert len(catalog_data["formats"]) <= index.count("](formats/")
    for f in catalog_data["formats"]:
        ref = skill / "references" / "formats" / f"{f['slug']}.md"
        assert ref.exists(), ref
        assert ref.read_text(encoding="utf-8") == f["markdown"]


def test_read_sample_and_path_safety():
    sample = catalog.read_sample("fastq", "example.fastq")
    assert sample["mode"] == "text"
    assert "@EAS54_6_R1_2_1_413_324" in sample["content"]
    assert sample["truncated"] is False
    # path traversal / absolute paths rejected
    for bad in ("../fasta/example.fasta", "/etc/passwd", "a/../../etc/passwd"):
        with pytest.raises(catalog.CatalogError):
            catalog.resolve_sample_path("fastq", bad)
    with pytest.raises(catalog.CatalogError):
        catalog.resolve_sample_path("fastq", "does-not-exist.fastq")
    # binary sample returns hex
    png = catalog.read_sample("png", "scatter.png", max_bytes=64)
    assert png["mode"] == "hex"
    assert "89 50 4e 47" in png["content"]
    assert png["truncated"] is True
    gz = catalog.read_sample("fastq", "example.fastq.gz", mode="hex", max_bytes=16)
    assert "1f 8b" in gz["content"]


def test_relative_markdown_links_resolve(catalog_data):
    import re
    root = Path(catalog_data["_root"])
    files = [root.parent / "README.md"] + [root / f["slug"] / "README.md" for f in catalog_data["formats"]]
    pat = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    broken = []
    for md in files:
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
        for target in pat.findall(text):
            target = target.strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = target.split("#", 1)[0]
            if not path or path.startswith("{{"):
                continue
            base = md.parent if md.name != "README.md" or md.parent == root.parent else md.parent
            candidate = (md.parent / path).resolve()
            if not candidate.exists():
                broken.append((str(md.relative_to(root.parent)), target))
    assert not broken, broken[:20]
