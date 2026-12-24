import hashlib
import json
import zipfile
from io import BytesIO
from pathlib import Path

from biosamples import catalog, cli, config, service

CORPUS = config.corpus_root()


def test_cli_fixture_export(tmp_path, capsys):
    out = tmp_path / "out"
    rc = cli.main(["fixture", "fastq", "--file", "example.fastq", "--out", str(out)])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 1
    exported = Path(payload["exported"][0]["exported"])
    assert exported == out / "fastq" / "example.fastq"
    src = (CORPUS / "fastq/example.fastq").read_bytes()
    assert exported.read_bytes() == src
    assert payload["exported"][0]["sha256"] == hashlib.sha256(src).hexdigest()


def test_cli_fixture_errors(tmp_path, capsys):
    rc = cli.main(["fixture", "nope", "--out", str(tmp_path / "out")])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["errors"]


def test_build_fixture_zip_hashes(catalog_data):
    data = service.build_fixture_zip(["qual"])
    zf = zipfile.ZipFile(BytesIO(data))
    manifest = json.loads(zf.read("manifest.json"))
    assert manifest["count"] == 1
    assert manifest["files"][0]["sha256"] == hashlib.sha256((CORPUS / "qual/example.qual").read_bytes()).hexdigest()


def test_service_export_fixtures_workdir_only(workdir):
    res = service.export_fixtures(["qual"], dest_dir="a")
    assert res["count"] == 1
    assert Path(res["exported"][0]["exported"]) == workdir / "a" / "qual" / "example.qual"
    try:
        service.export_fixtures(["qual"], dest_dir="../outside")
    except service.InputError:
        pass
    else:
        raise AssertionError("escaping the work directory should fail")


def test_cli_detect_validate_list(capsys):
    assert cli.main(["list", "fastq"]) == 0
    assert "fastq" in capsys.readouterr().out
    assert cli.main(["detect", str(CORPUS / "fastq/example.fastq")]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["candidates"][0]["slug"] == "fastq"
    assert cli.main(["validate", str(CORPUS / "fastq/example.fastq"), "--format", "fastq"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["valid"] is True


def test_cli_mcp_selftest(capsys):
    assert cli.main(["mcp", "--selftest"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True
    assert "list_formats" in out["tools"]
