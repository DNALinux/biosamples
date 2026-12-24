"""Generated catalog: loading, searching, path-safe sample access."""

from __future__ import annotations

import gzip
import json
import os
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from . import config

_CACHE: Dict[str, Any] = {}

MAX_READ_BYTES = 1024 * 1024


class CatalogError(Exception):
    """Invalid slug, file path, or missing catalog."""


def load_catalog(path: Optional[Path] = None, refresh: bool = False) -> Dict[str, Any]:
    path = Path(path) if path else config.catalog_path()
    key = str(path)
    if not refresh and key in _CACHE:
        return _CACHE[key]
    if not path.exists():
        raise CatalogError(
            f"catalog not found at {path}; run 'biosamples build-catalog' or 'scripts/build_catalog.py'"
        )
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    data["_root"] = str(config.corpus_root())
    _CACHE[key] = data
    return data


def clear_cache() -> None:
    _CACHE.clear()


def formats(cat: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    cat = cat or load_catalog()
    return cat["formats"]


def format_map(cat: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    return {f["slug"]: f for f in formats(cat)}


def get_format(slug: str, cat: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    fm = format_map(cat)
    if slug not in fm:
        raise CatalogError(f"unknown format: {slug}")
    return fm[slug]


def _summary(f: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "slug": f["slug"],
        "title": f["title"],
        "summary": f.get("summary", ""),
        "file_count": len(f.get("files", [])),
        "files": [x["path"] for x in f.get("files", [])][:12],
    }


def list_formats(query: Optional[str] = None, limit: int = 200) -> List[Dict[str, Any]]:
    items = formats()
    if query:
        q = query.lower().strip()
        def match(f: Dict[str, Any]) -> bool:
            hay = " ".join(
                [f["slug"], f.get("title", ""), f.get("summary", ""),
                 " ".join(x["path"] for x in f.get("files", []))]
            ).lower()
            return all(term in hay for term in q.split())
        items = [f for f in items if match(f)]
    return [_summary(f) for f in items[:limit]]


def search_formats(query: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Full-text search across format READMEs, returning ranked matches."""
    q = query.lower().strip()
    if not q:
        return []
    terms = q.split()
    results = []
    for f in formats():
        title = f.get("title", "").lower()
        slug = f["slug"].lower()
        summary = f.get("summary", "").lower()
        body = f.get("markdown", "").lower()
        score = 0
        snippet = ""
        for term in terms:
            if term == slug or term in slug:
                score += 20
            if term in title:
                score += 10
            if term in summary:
                score += 5
            count = body.count(term)
            if count:
                score += min(count, 20)
                if not snippet:
                    idx = body.find(term)
                    raw = f.get("markdown", "")
                    start = max(0, idx - 80)
                    snippet = raw[start:idx + 160].replace("\n", " ")
        if score:
            results.append({
                **_summary(f),
                "score": score,
                "snippet": snippet.strip(),
            })
    results.sort(key=lambda x: (-x["score"], x["slug"]))
    return results[:limit]


def _sample_index(f: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {x["path"]: x for x in f.get("files", [])}


def list_samples(slug: str) -> Dict[str, Any]:
    f = get_format(slug)
    return {
        "slug": slug,
        "title": f["title"],
        "readme": f["readme_path"],
        "files": f.get("files", []),
        "warnings": f.get("warnings", []),
    }


def resolve_sample_path(slug: str, relpath: str, cat: Optional[Dict[str, Any]] = None) -> Path:
    """Resolve a sample path, guaranteeing it stays inside the format folder."""
    f = get_format(slug, cat)
    root = Path((cat or load_catalog())["_root"]).resolve()
    folder = (root / slug).resolve()
    if relpath in ("", "README.md"):
        relpath = "README.md"
    # Reject absolute paths and traversal before touching the filesystem.
    p = Path(relpath)
    if p.is_absolute() or any(part == ".." for part in p.parts):
        raise CatalogError("invalid sample path")
    target = (folder / p).resolve()
    try:
        target.relative_to(folder)
    except ValueError as exc:
        raise CatalogError("path escapes the format folder") from exc
    if not target.is_file():
        raise CatalogError(f"sample not found: {slug}/{relpath}")
    return target


def read_sample_bytes(slug: str, relpath: str, max_bytes: int = MAX_READ_BYTES) -> Dict[str, Any]:
    max_bytes = max(1, min(int(max_bytes), MAX_READ_BYTES))
    target = resolve_sample_path(slug, relpath)
    with target.open("rb") as fh:
        data = fh.read(max_bytes + 1)
    truncated = len(data) > max_bytes
    data = data[:max_bytes]
    return {"path": f"{slug}/{relpath}", "data": data, "truncated": truncated}


def is_text(data: bytes) -> bool:
    if b"\x00" in data[:8192]:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        # Allow common single-byte encodings.
        try:
            data.decode("latin-1")
            return True
        except UnicodeDecodeError:
            return False


def hex_dump(data: bytes, width: int = 16) -> str:
    lines = []
    for off in range(0, len(data), width):
        chunk = data[off:off + width]
        hexpart = " ".join(f"{b:02x}" for b in chunk)
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{off:08x}: {hexpart:<{width * 3 - 1}}  {asc}")
    return "\n".join(lines)


def read_sample(slug: str, relpath: str, mode: str = "auto",
                max_bytes: int = 8192, cat: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    max_bytes = max(1, min(int(max_bytes), MAX_READ_BYTES))
    target = resolve_sample_path(slug, relpath, cat)
    with target.open("rb") as fh:
        raw = fh.read(max_bytes + 1)
    truncated = len(raw) > max_bytes
    raw = raw[:max_bytes]
    if mode == "auto":
        mode = "text" if is_text(raw) else "hex"
    if mode == "hex":
        content = hex_dump(raw)
    elif mode == "text":
        content = raw.decode("utf-8", errors="replace")
    else:
        raise CatalogError("mode must be text, hex or auto")
    return {
        "slug": slug,
        "path": relpath,
        "size": target.stat().st_size,
        "shown_bytes": len(raw),
        "truncated": truncated,
        "mode": mode,
        "content": content,
    }


def file_kind(data: bytes, name: str) -> str:
    if data.startswith(b"version https://git-lfs.github.com/spec/v1"):
        return "lfs-pointer"
    suffixes = Path(name).suffixes
    last = suffixes[-1].lower() if suffixes else ""
    if last in {".bai", ".csi", ".tbi", ".crai", ".gzi", ".fai", ".idx"}:
        return "index"
    if data[:2] == b"\x1f\x8b" or data[:3] == b"BZh" or data[:4] == b"PK\x03\x04" \
            or last in {".gz", ".bgz", ".bz2", ".zip", ".xz"}:
        return "compressed"
    if is_text(data[:8192]):
        return "text"
    return "binary"


def compression_of(data: bytes, name: str) -> str:
    if data[:2] == b"\x1f\x8b":
        if len(data) > 12 and (data[3] & 4) and data[12:14] == b"BC":
            return "bgzf"
        return "gzip"
    if data[:3] == b"BZh":
        return "bzip2"
    if data[:4] == b"PK\x03\x04":
        return "zip"
    return "none"


def gzip_prefix(data: bytes, limit: int = 512 * 1024) -> bytes:
    try:
        with gzip.GzipFile(fileobj=__import__("io").BytesIO(data)) as fh:
            return fh.read(limit)
    except Exception:
        return b""


def stats(cat: Optional[Dict[str, Any]] = None) -> Dict[str, int]:
    cat = cat or load_catalog()
    return cat.get("stats", {})
