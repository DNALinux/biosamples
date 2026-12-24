"""Build catalog/catalog.json and generated skill references from the corpus READMEs."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import config
from .catalog import compression_of, file_kind

LISTING_LINE = re.compile(r"^(.+?)\s{2,}([\d.]+)\s*(B|KB|MB|GB)\s*$")
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_head(path: Path, n: int = 8192) -> bytes:
    with path.open("rb") as fh:
        return fh.read(n)


def parse_listing(markdown: str) -> List[Tuple[str, str]]:
    m = re.search(r"\*\*Files here[^:]*:\*\*\s*\n+```[^\n]*\n(.*?)\n```", markdown, re.S)
    if not m:
        return []
    entries = []
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        lm = LISTING_LINE.match(line)
        if lm:
            entries.append((lm.group(1).strip(), f"{lm.group(2)} {lm.group(3)}"))
    return entries


def parse_readme(markdown: str) -> Dict[str, Any]:
    lines = markdown.splitlines()
    title = ""
    title_idx = 0
    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            title_idx = i
            break

    # Intro text between title and "**Files here"
    intro_lines = []
    files_marker = None
    for i in range(title_idx + 1, len(lines)):
        if lines[i].lstrip().startswith("**Files here"):
            files_marker = i
            break
        intro_lines.append(lines[i])
    summary = "\n".join(intro_lines).strip()

    def field(name: str) -> str:
        pat = re.compile(rf"^\*\*{re.escape(name)}:\*\*\s*(.*)$")
        for i, line in enumerate(lines):
            m = pat.match(line)
            if m:
                text = m.group(1).strip()
                # Capture continuation lines if any.
                j = i + 1
                while j < len(lines) and lines[j].strip() and not lines[j].startswith("**") \
                        and not lines[j].startswith("#") and not lines[j].startswith("```"):
                    text += " " + lines[j].strip()
                    j += 1
                return text
        return ""

    provenance = field("Where they come from")
    references = field("Reference files")

    # Split level-2 sections.
    sections: Dict[str, str] = {}
    heads = [(i, l) for i, l in enumerate(lines) if l.startswith("## ")]
    for idx, (i, line) in enumerate(heads):
        end = heads[idx + 1][0] if idx + 1 < len(heads) else len(lines)
        sections[line[3:].strip()] = "\n".join(lines[i:end]).strip()

    format_md = ""
    for head, body in sections.items():
        if head.lower().startswith("the format") or head.lower().startswith("format"):
            format_md = body
            break
    if not format_md:
        for head, body in sections.items():
            if head.lower() != "sources":
                format_md = body
                break

    # Gotchas subsection is wherever "### Things a reader must cope with" appears.
    gotchas_md = ""
    gm = re.search(r"^### Things a reader must cope with\s*$\n(.*?)(?=^## |^### |\Z)",
                   markdown, re.M | re.S)
    if gm:
        gotchas_md = gm.group(0).strip()

    sources_md = ""
    for head, body in sections.items():
        if head.lower() == "sources":
            sources_md = body
            break
    links = [{"title": t, "url": u} for t, u in LINK_RE.findall(sources_md)]

    return {
        "title": title,
        "summary": summary,
        "provenance": provenance,
        "references": references,
        "sections": {
            "format": format_md,
            "gotchas": gotchas_md,
            "sources": sources_md,
        },
        "sources": links,
    }


def discover_folders(corpus: Path) -> List[Path]:
    out = []
    for p in sorted(corpus.iterdir(), key=lambda x: x.name.lower()):
        if not p.is_dir() or p.name.startswith("."):
            continue
        if p.name in config.NON_CORPUS_DIRS:
            continue
        if (p / "README.md").is_file():
            out.append(p)
    return out


def build_format(folder: Path, corpus: Path) -> Dict[str, Any]:
    slug = folder.name
    readme_path = folder / "README.md"
    markdown = readme_path.read_text(encoding="utf-8")
    meta = parse_readme(markdown)
    listed = parse_listing(markdown)

    files = []
    on_disk = set()
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(folder).as_posix()
        if rel == "README.md":
            continue
        on_disk.add(rel)
        head = _read_head(path)
        files.append({
            "path": rel,
            "name": path.name,
            "ext": path.suffix.lower(),
            "size": path.stat().st_size,
            "sha256": _sha256(path),
            "kind": file_kind(head, rel),
            "compression": compression_of(head, rel),
        })

    listed_paths = {p for p, _ in listed if p != "README.md"}
    warnings: List[str] = []
    missing = sorted(listed_paths - on_disk)
    unlisted = sorted(on_disk - listed_paths)
    for m in missing:
        warnings.append(f"listed in README but not on disk: {m}")
    for u in unlisted:
        warnings.append(f"on disk but not listed in README: {u}")
    for f in files:
        if f["kind"] == "lfs-pointer":
            warnings.append(f"Git LFS pointer, not full content: {f['path']}")

    return {
        "slug": slug,
        "title": meta["title"] or slug,
        "summary": meta["summary"],
        "readme_path": f"{slug}/README.md",
        "markdown": markdown,
        "sections": meta["sections"],
        "provenance": meta["provenance"],
        "references": meta["references"],
        "sources": meta["sources"],
        "files": files,
        "listed_files": [{"path": p, "size": s} for p, s in listed],
        "warnings": warnings,
    }


def read_root_meta() -> Dict[str, Any]:
    meta: Dict[str, Any] = {"name": "biosamples"}
    root = config.repo_root()
    readme = root / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        m = re.search(r"^# (.+)$", text, re.M)
        if m:
            meta["name"] = m.group(1).strip()
        m = re.search(r"^A reference collection.*$", text, re.M)
        if m:
            meta["description"] = m.group(0).strip()
    cff = root / "CITATION.cff"
    if cff.exists():
        text = cff.read_text(encoding="utf-8")
        for key in ("version", "date-released", "license"):
            m = re.search(rf"^{key}:\s*(.+)$", text, re.M)
            if m:
                meta[key] = m.group(1).strip().strip('"').strip("'")
    return meta


def build_catalog(corpus: Optional[Path] = None) -> Dict[str, Any]:
    corpus = Path(corpus) if corpus else config.corpus_root()
    folders = discover_folders(corpus)
    fmt_list = [build_format(f, corpus) for f in folders]
    total_files = sum(len(f["files"]) for f in fmt_list)
    total_bytes = sum(x["size"] for f in fmt_list for x in f["files"])
    return {
        "schema_version": 1,
        "meta": read_root_meta(),
        "stats": {
            "formats": len(fmt_list),
            "files": total_files,
            "bytes": total_bytes,
        },
        "formats": fmt_list,
    }


def write_skill_references(catalog: Dict[str, Any], skill_root: Optional[Path] = None) -> None:
    """Copy all READMEs and a format index into the skill references folder."""
    if skill_root is None:
        skill_root = config.skill_root()
    skill_root = Path(skill_root)
    ref_dir = skill_root / "references" / "formats"
    if ref_dir.exists():
        shutil.rmtree(ref_dir)
    ref_dir.mkdir(parents=True, exist_ok=True)

    lines = [
        "# biosamples format index",
        "",
        "Generated from the corpus READMEs. Each link points to a local copy of the",
        "folder README with the format walkthrough, gotchas, sources, and the list of",
        "sample files.",
        "",
        "| Folder | Format | Files | Summary |",
        "|---|---|---|---|",
    ]
    for f in catalog["formats"]:
        (ref_dir / f"{f['slug']}.md").write_text(f["markdown"], encoding="utf-8")
        summary = " ".join(f["summary"].split())
        if len(summary) > 160:
            summary = summary[:157].rstrip() + "..."
        summary = summary.replace("|", "\\|")
        lines.append(
            f"| [`{f['slug']}/`](formats/{f['slug']}.md) | {f['title']} | "
            f"{len(f['files'])} | {summary} |"
        )
    lines.append("")
    (skill_root / "references" / "format-index.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def write_catalog(catalog: Dict[str, Any], path: Optional[Path] = None,
                  skill_root: Optional[Path] = None, write_skill: bool = True) -> Path:
    path = Path(path) if path else config.catalog_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(catalog, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    if write_skill:
        write_skill_references(catalog, skill_root)
    return path


def main(args: Optional[List[str]] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Build biosamples catalog and skill references")
    parser.add_argument("--corpus", default=None, help="corpus root directory")
    parser.add_argument("--catalog", default=None, help="output catalog.json path")
    parser.add_argument("--skill-root", default=None, help="skill directory to write references into")
    parser.add_argument("--no-skill", action="store_true", help="skip writing skill references")
    ns = parser.parse_args(args)
    corpus = Path(ns.corpus) if ns.corpus else config.corpus_root()
    cat = build_catalog(corpus)
    out = write_catalog(
        cat,
        Path(ns.catalog) if ns.catalog else None,
        Path(ns.skill_root) if ns.skill_root else config.skill_root(),
        write_skill=not ns.no_skill,
    )
    s = cat["stats"]
    print(f"wrote {out}: {s['formats']} formats, {s['files']} files, {s['bytes']} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
