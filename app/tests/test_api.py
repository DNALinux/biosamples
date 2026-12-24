import base64
import hashlib
import io
import json
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from biosamples import config, service

CORPUS = config.corpus_root()
from biosamples.serve import create_app, create_asgi_app


@pytest.fixture()
def client(workdir):
    return TestClient(create_app())


def test_health_and_html_pages(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert r.json()["stats"]["formats"] == 106

    r = client.get("/")
    assert r.status_code == 200
    assert b"FASTQ" in r.content and b"fastq" in r.content

    r = client.get("/?q=fastq")
    assert r.status_code == 200
    assert b"FASTQ" in r.content

    r = client.get("/formats/fastq")
    assert r.status_code == 200
    assert b"The format, line by line" in r.content
    assert b"Download fixture zip" in r.content

    r = client.get("/formats/no-such")
    assert r.status_code == 404

    r = client.get("/preview/fastq/example.fastq")
    assert r.status_code == 200
    assert b"EAS54_6_R1_2_1_413_324" in r.content

    r = client.get("/preview/png/scatter.png")
    assert r.status_code == 200
    assert b"89 50 4e 47" in r.content

    r = client.get("/detect")
    assert r.status_code == 200
    assert b"Detect format" in r.content


def test_download_and_path_safety(client):
    r = client.get("/formats/fastq/files/example.fastq")
    assert r.status_code == 200
    assert r.content == (CORPUS / "fastq/example.fastq").read_bytes()
    assert "attachment" in r.headers["content-disposition"]

    # encoded traversal and odd paths are rejected
    for url in (
        "/formats/fastq/files/..%2ffasta%2fexample.fasta",
        "/api/formats/fastq/preview/..%2f..%2fetc%2fpasswd",
        "/preview/fastq/%2e%2e/%2e%2e/etc/passwd",
    ):
        r = client.get(url)
        assert r.status_code in (400, 404), (url, r.status_code)
    r = client.get("/formats/fastq/files/missing.fastq")
    assert r.status_code == 404


def test_api_formats_and_search(client):
    r = client.get("/api/formats?q=fastq")
    assert r.status_code == 200
    assert any(f["slug"] == "fastq" for f in r.json()["formats"])

    r = client.get("/api/formats/fastq")
    data = r.json()
    assert data["title"] == "FASTQ"
    assert data["sections"]["format"]
    assert data["sources"]

    r = client.get("/api/formats/fastq/files")
    paths = [f["path"] for f in r.json()["files"]]
    assert "example.fastq" in paths

    r = client.get("/api/formats/fastq/preview/example.fastq?max_bytes=32")
    data = r.json()
    assert data["mode"] == "text"
    assert data["truncated"] is True
    assert len(data["content"]) == 32

    r = client.get("/api/search?q=Phred")
    assert r.status_code == 200
    assert r.json()["results"]


def test_detect_api_multipart_json_base64_and_raw(client):
    data = (CORPUS / "fastq/example.fastq").read_bytes()
    r = client.post("/api/detect", files={"file": ("example.fastq", data)})
    assert r.status_code == 200
    body = r.json()
    assert body["candidates"][0]["slug"] == "fastq"
    assert body["candidates"][0]["title"] == "FASTQ"
    assert body["candidates"][0]["confidence"] == "high"

    r = client.post("/api/detect", json={
        "content_base64": base64.b64encode(data).decode(),
        "filename": "example.fastq",
    })
    assert r.status_code == 200
    assert r.json()["candidates"][0]["slug"] == "fastq"

    # raw body (no filename) still identifies FASTQ from content
    r = client.post("/api/detect", content=data)
    assert r.status_code == 200
    assert r.json()["candidates"][0]["slug"] == "fastq"

    r = client.post("/api/detect", json={"content_base64": "!!!notbase64"})
    assert r.status_code == 400


def test_validate_api_and_forms(client):
    data = (CORPUS / "fastq/example.fastq").read_bytes()
    r = client.post("/api/validate", files={"file": ("example.fastq", data)},
                    data={"format": "fastq"})
    assert r.status_code == 200
    assert r.json()["valid"] is True
    assert r.json()["checks"]

    bad = b"@r\nACGT\n+\nII\n"
    r = client.post("/api/validate", files={"file": ("bad.fastq", bad)})
    assert r.status_code == 200
    body = r.json()
    assert body["detected"] == "fastq"
    assert body["valid"] is False
    assert any("sequence 4 vs quality 2" in e for e in body["errors"])

    r = client.post("/api/validate", json={
        "content_base64": base64.b64encode(data).decode(),
        "format": "fastq",
    })
    assert r.status_code == 200 and r.json()["valid"] is True

    r = client.post("/api/validate", files={"file": ("x", b"whatever")},
                    data={"format": "no-such"})
    assert r.status_code == 200
    assert r.json()["supported"] is False
    assert r.json()["valid"] is None

    # HTML forms
    r = client.post("/detect", files={"file": ("example.fastq", data)})
    assert r.status_code == 200
    assert b"FASTQ" in r.content and b"high" in r.content

    r = client.post("/validate", files={"file": ("example.fastq", data)},
                    data={"format": "fastq"})
    assert r.status_code == 200
    assert b"valid" in r.content

    r = client.post("/validate", files={"file": ("bad.fastq", bad)},
                    data={"format": "fastq"})
    assert r.status_code == 200
    assert b"invalid" in r.content


def test_upload_size_limit(client, monkeypatch):
    monkeypatch.setattr(service, "MAX_UPLOAD_BYTES", 32)
    r = client.post("/api/detect", files={"file": ("big.fastq", b"x" * 64)})
    assert r.status_code == 413
    r = client.post("/detect", files={"file": ("big.fastq", b"x" * 64)})
    assert r.status_code == 413


def test_fixtures_api_zip_manifest_and_hashes(client):
    r = client.get("/api/fixtures?formats=qual")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/zip"
    zf = zipfile.ZipFile(io.BytesIO(r.content))
    names = zf.namelist()
    assert "manifest.json" in names
    assert "qual/example.qual" in names
    manifest = json.loads(zf.read("manifest.json"))
    assert manifest["count"] == 1
    entry = manifest["files"][0]
    src = (CORPUS / "qual/example.qual")
    assert entry["sha256"] == hashlib.sha256(src.read_bytes()).hexdigest()
    assert zf.read("qual/example.qual") == src.read_bytes()

    # POST with selected file subset
    r = client.post("/api/fixtures", json={
        "formats": ["fastq"],
        "files": {"fastq": ["example.fastq"]},
    })
    assert r.status_code == 200
    zf = zipfile.ZipFile(io.BytesIO(r.content))
    assert "fastq/example.fastq" in zf.namelist()
    assert "fastq/tricky.fastq" not in zf.namelist()
    assert zf.read("fastq/example.fastq") == (CORPUS / "fastq/example.fastq").read_bytes()

    assert client.get("/api/fixtures?formats=nope").status_code == 404
    assert client.get("/api/fixtures").status_code in (400, 422)
    r = client.post("/api/fixtures", json={"formats": ["fastq"], "files": {"fastq": ["../x"]}})
    assert r.status_code == 200  # bad paths are skipped, manifest records what was written
    zf = zipfile.ZipFile(io.BytesIO(r.content))
    manifest = json.loads(zf.read("manifest.json"))
    assert all(".." not in f["path"] for f in manifest["files"])


def test_mcp_http_mount():
    app = create_asgi_app()
    with TestClient(app) as c:
        assert c.get("/healthz").status_code == 200
        headers = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
        init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                           "clientInfo": {"name": "pytest", "version": "0.1"}}}
        r = c.post("/mcp", json=init, headers=headers)
        assert r.status_code == 200
        assert "biosamples" in r.text
        sid = r.headers.get("mcp-session-id")
        assert sid
        headers2 = dict(headers, **{"mcp-session-id": sid})
        r = c.post("/mcp/", json={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
                   headers=headers2)
        assert r.status_code == 200
        for name in ("list_formats", "get_format", "detect_format", "validate_file", "export_fixture"):
            assert name in r.text
