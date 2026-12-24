import asyncio
import base64
import hashlib
import json
from pathlib import Path

import pytest

from biosamples import config
from biosamples.mcp_server import create_mcp_server

CORPUS = config.corpus_root()

TOOL_NAMES = {
    "list_formats", "search_formats", "get_format", "list_samples", "read_sample",
    "detect_format", "validate_file", "export_fixture", "export_fixtures",
}


def call(mcp, name, args=None):
    """Call an MCP tool synchronously and return its structured result."""
    async def go():
        res = await mcp.call_tool(name, args or {})
        content, structured = res
        if isinstance(structured, dict) and "result" in structured:
            return structured["result"]
        return json.loads(content[0].text)
    return asyncio.run(go())


def test_tool_list_and_reference_tools(workdir):
    mcp = create_mcp_server()
    tools = asyncio.run(mcp.list_tools())
    assert {t.name for t in tools} == TOOL_NAMES

    res = call(mcp, "list_formats", {"query": "fastq"})
    assert any(f["slug"] == "fastq" for f in res)

    res = call(mcp, "search_formats", {"query": "phred", "limit": 5})
    assert res and any(r["slug"] in ("fastq", "qual") for r in res)

    res = call(mcp, "get_format", {"slug": "fastq"})
    assert res["title"] == "FASTQ"
    assert "The format, line by line" in res["sections"]["format"]
    assert res["sources"]

    res = call(mcp, "list_samples", {"slug": "fastq"})
    assert "example.fastq" in {f["path"] for f in res["files"]}

    res = call(mcp, "read_sample", {"slug": "fastq", "path": "example.fastq", "max_bytes": 16})
    assert res["mode"] == "text" and res["truncated"] is True

    with pytest.raises(Exception):
        call(mcp, "get_format", {"slug": "nope"})


def test_detect_and_validate_tools(workdir):
    mcp = create_mcp_server()
    data = (CORPUS / "fastq/example.fastq").read_bytes()
    b64 = base64.b64encode(data).decode()

    res = call(mcp, "detect_format", {"content_base64": b64, "filename": "example.fastq"})
    assert res["candidates"][0]["slug"] == "fastq"
    assert res["candidates"][0]["confidence"] == "high"

    # work-dir path input
    (workdir / "input.fastq").write_bytes(data)
    res = call(mcp, "detect_format", {"path": "input.fastq"})
    assert res["candidates"][0]["slug"] == "fastq"

    # traversal rejected
    with pytest.raises(Exception):
        call(mcp, "detect_format", {"path": "../outside.fastq"})

    res = call(mcp, "validate_file", {"format_slug": "fastq", "content_base64": b64})
    assert res["valid"] is True

    bad = base64.b64encode(b"@r\nACGT\n+\nII\n").decode()
    res = call(mcp, "validate_file", {"format_slug": "fastq", "content_base64": bad})
    assert res["valid"] is False
    assert any("sequence 4 vs quality 2" in e for e in res["errors"])

    res = call(mcp, "validate_file", {"format_slug": "auto", "content_base64": b64})
    assert res["format"] == "fastq" and res["valid"] is True

    res = call(mcp, "validate_file", {"format_slug": "mz5", "content_base64": b64})
    assert res["supported"] is True or res["valid"] is False


def test_export_fixture_tools(workdir):
    mcp = create_mcp_server()
    res = call(mcp, "export_fixture", {
        "slug": "fastq", "path": "example.fastq", "dest_dir": "fx",
    })
    assert res["count"] == 1
    entry = res["exported"][0]
    exported = Path(entry["exported"])
    assert exported == workdir / "fx" / "fastq" / "example.fastq"
    assert exported.read_bytes() == (CORPUS / "fastq/example.fastq").read_bytes()
    assert entry["sha256"] == hashlib.sha256(exported.read_bytes()).hexdigest()

    res = call(mcp, "export_fixtures", {"slugs": ["qual", "fastq"], "dest_dir": "fx2"})
    assert res["count"] >= 4
    assert (workdir / "fx2" / "qual" / "example.qual").exists()
    assert any(e["slug"] == "qual" for e in res["exported"])

    # unknown slug reported, traversal rejected
    res = call(mcp, "export_fixtures", {"slugs": ["qual", "nope"], "dest_dir": "fx3"})
    assert res["count"] == 1
    assert res["errors"]
    res = call(mcp, "export_fixture", {
        "slug": "fastq", "path": "../fasta/example.fasta", "dest_dir": "fx4",
    })
    assert res["count"] == 0 and res["errors"]
    with pytest.raises(Exception):
        call(mcp, "export_fixture", {
            "slug": "fastq", "path": "example.fastq", "dest_dir": "../escape",
        })
