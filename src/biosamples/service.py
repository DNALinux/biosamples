"""Shared service helpers used by the REST API, MCP tools and CLI."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from . import catalog, config
from .detect import detect_bytes
from .validate import validate_bytes

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


class InputError(Exception):
    """Bad user-supplied input (size limit, path, base64)."""


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def enrich_detection(res: Dict[str, Any]) -> Dict[str, Any]:
    cat = catalog.load_catalog()
    titles = {f["slug"]: f["title"] for f in catalog.formats(cat)}
    for c in res.get("candidates", []):
        c["title"] = titles.get(c["slug"], c["slug"])
    return res


def resolve_work_path(path: str) -> Path:
    """Resolve a user-supplied path inside the writable work directory."""
    work = config.work_dir().resolve()
    work.mkdir(parents=True, exist_ok=True)
    p = Path(path)
    if p.is_absolute():
        target = p.resolve()
    else:
        target = (work / p).resolve()
    try:
        target.relative_to(work)
    except ValueError as exc:
        raise InputError(f"path must be inside the work directory ({work})") from exc
    return target


def bytes_from_input(content_base64: Optional[str] = None,
                     path: Optional[str] = None,
                     filename: Optional[str] = None) -> tuple:
    """Return (data, effective_filename) from base64 or a work-dir path."""
    if content_base64 is not None:
        try:
            data = base64.b64decode(content_base64, validate=True)
        except Exception as exc:
            raise InputError(f"invalid base64 content: {exc}") from exc
        if len(data) > MAX_UPLOAD_BYTES:
            raise InputError(f"content exceeds {MAX_UPLOAD_BYTES} bytes")
        return data, filename
    if path is not None:
        target = resolve_work_path(path)
        if not target.is_file():
            raise InputError(f"file not found in work directory: {path}")
        if target.stat().st_size > MAX_UPLOAD_BYTES:
            raise InputError(f"file exceeds {MAX_UPLOAD_BYTES} bytes")
        return target.read_bytes(), filename or target.name
    raise InputError("provide content_base64 or path")


def run_detect(data: bytes, filename: Optional[str] = None) -> Dict[str, Any]:
    if len(data) > MAX_UPLOAD_BYTES:
        raise InputError(f"input exceeds {MAX_UPLOAD_BYTES} bytes")
    return enrich_detection(detect_bytes(data, filename=filename))


def run_validate(data: bytes, format_slug: Optional[str] = None,
                 filename: Optional[str] = None) -> Dict[str, Any]:
    if len(data) > MAX_UPLOAD_BYTES:
        raise InputError(f"input exceeds {MAX_UPLOAD_BYTES} bytes")
    res = validate_bytes(data, format_slug=format_slug or "auto", filename=filename)
    cat = catalog.load_catalog()
    try:
        if res.get("format"):
            res["title"] = catalog.get_format(res["format"], cat)["title"]
    except catalog.CatalogError:
        pass
    if res.get("detected"):
        try:
            res["detected_title"] = catalog.get_format(res["detected"], cat)["title"]
        except catalog.CatalogError:
            pass
    return res


def _selected_paths(slug: str, relpath: Optional[str],
                    cat: Optional[Dict[str, Any]] = None) -> List[str]:
    f = catalog.get_format(slug, cat)
    if relpath:
        # validate path against resolve_sample_path
        catalog.resolve_sample_path(slug, relpath, cat)
        return [relpath]
    return [x["path"] for x in f.get("files", [])]


def export_fixtures(slugs: Iterable[str], dest_dir: str = "fixtures",
                    files: Optional[Dict[str, List[str]]] = None,
                    cat: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Copy selected formats' sample files into work_dir/dest_dir."""
    cat = cat or catalog.load_catalog()
    dest = resolve_work_path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    entries = []
    errors = []
    for slug in slugs:
        try:
            f = catalog.get_format(slug, cat)
        except catalog.CatalogError as exc:
            errors.append(str(exc))
            continue
        wanted = files.get(slug) if files else None
        if wanted:
            relpaths = []
            for rp in wanted:
                try:
                    catalog.resolve_sample_path(slug, rp, cat)
                    relpaths.append(rp)
                except catalog.CatalogError as exc:
                    errors.append(str(exc))
        else:
            relpaths = _selected_paths(slug, None, cat)
        for rp in relpaths:
            src = catalog.resolve_sample_path(slug, rp, cat)
            out = dest / slug / rp
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)
            entries.append({
                "slug": slug,
                "path": rp,
                "source": str(src),
                "exported": str(out),
                "size": out.stat().st_size,
                "sha256": _sha256(out),
            })
    return {
        "dest_dir": str(dest),
        "exported": entries,
        "errors": errors,
        "count": len(entries),
    }


def build_fixture_zip(slugs: Iterable[str], files: Optional[Dict[str, List[str]]] = None,
                      cat: Optional[Dict[str, Any]] = None) -> bytes:
    cat = cat or catalog.load_catalog()
    buf = io.BytesIO()
    manifest = []
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for slug in slugs:
            try:
                f = catalog.get_format(slug, cat)
            except catalog.CatalogError:
                continue
            wanted = files.get(slug) if files else None
            if wanted:
                relpaths = []
                for rp in wanted:
                    try:
                        catalog.resolve_sample_path(slug, rp, cat)
                        relpaths.append(rp)
                    except catalog.CatalogError:
                        continue
            else:
                relpaths = _selected_paths(slug, None, cat)
            for rp in relpaths:
                src = catalog.resolve_sample_path(slug, rp, cat)
                arcname = f"{slug}/{rp}"
                zf.write(src, arcname)
                manifest.append({
                    "slug": slug,
                    "path": rp,
                    "arcname": arcname,
                    "size": src.stat().st_size,
                    "sha256": _sha256(src),
                })
        zf.writestr("manifest.json", json.dumps(
            {"source": "biosamples", "count": len(manifest), "files": manifest},
            indent=1, ensure_ascii=False))
    return buf.getvalue()
