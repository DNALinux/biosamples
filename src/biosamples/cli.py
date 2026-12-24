"""Command-line interface for the biosamples service."""

from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path

from . import catalog, config, service


def cmd_build_catalog(args: argparse.Namespace) -> int:
    from .build import main as build_main
    return build_main([a for a in (
        ["--corpus", args.corpus] if args.corpus else []
    ) + (["--catalog", args.catalog] if args.catalog else []) +
        (["--skill-root", args.skill_root] if args.skill_root else []) +
        (["--no-skill"] if args.no_skill else [])])


def cmd_serve(args: argparse.Namespace) -> int:
    import uvicorn
    from .serve import create_asgi_app
    uvicorn.run(create_asgi_app(), host=args.host, port=args.port, log_level=args.log_level)
    return 0


def cmd_mcp(args: argparse.Namespace) -> int:
    from .mcp_server import main as mcp_main
    if args.selftest:
        import asyncio
        from .mcp_server import create_mcp_server
        mcp = create_mcp_server()
        tools = asyncio.run(mcp.list_tools())
        names = [t.name for t in tools]
        print(json.dumps({"ok": True, "tools": names}, indent=1))
        return 0
    mcp_main(transport=args.transport)
    return 0


def cmd_detect(args: argparse.Namespace) -> int:
    if args.base64:
        data = base64.b64decode(args.base64)
        filename = args.filename
    else:
        p = Path(args.path)
        data = p.read_bytes()
        filename = args.filename or p.name
    res = service.run_detect(data, filename=filename)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    p = Path(args.path)
    res = service.run_validate(p.read_bytes(), format_slug=args.format, filename=p.name)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("valid") is not False else 1


def cmd_fixture(args: argparse.Namespace) -> int:
    """CLI fixture export: --out may be any path (not restricted to work dir)."""
    if args.out:
        dest = Path(args.out)
    else:
        dest = config.work_dir() / "fixtures"
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    cat = catalog.load_catalog()
    entries = []
    errors = []
    import shutil, hashlib

    def sha(path: Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                h.update(chunk)
        return h.hexdigest()

    slugs = args.formats
    if args.all:
        slugs = [f["slug"] for f in catalog.formats(cat)]
    for slug in slugs:
        try:
            f = catalog.get_format(slug, cat)
        except catalog.CatalogError as exc:
            errors.append(str(exc))
            continue
        if args.file:
            relpaths = []
            for rp in args.file:
                try:
                    catalog.resolve_sample_path(slug, rp, cat)
                    relpaths.append(rp)
                except catalog.CatalogError as exc:
                    errors.append(str(exc))
        else:
            relpaths = [x["path"] for x in f.get("files", [])]
        for rp in relpaths:
            src = catalog.resolve_sample_path(slug, rp, cat)
            out = dest / slug / rp
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)
            entries.append({"slug": slug, "path": rp, "exported": str(out),
                            "size": out.stat().st_size, "sha256": sha(out)})
    print(json.dumps({"dest_dir": str(dest), "count": len(entries),
                      "exported": entries, "errors": errors}, indent=2, ensure_ascii=False))
    return 0 if not errors else 1


def cmd_list(args: argparse.Namespace) -> int:
    res = catalog.list_formats(query=args.query)
    for f in res:
        print(f"{f['slug']:16} {f['file_count']:3}  {f['title']}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="biosamples",
                                     description="biosamples corpus, detector, validator, MCP and web service")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("build-catalog", help="build catalog.json and skill references")
    p.add_argument("--corpus")
    p.add_argument("--catalog")
    p.add_argument("--skill-root")
    p.add_argument("--no-skill", action="store_true")
    p.set_defaults(func=cmd_build_catalog)

    p = sub.add_parser("serve", help="serve web app, REST API and MCP over HTTP")
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--log-level", default="info")
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("mcp", help="run MCP server")
    p.add_argument("--transport", default="stdio", choices=["stdio", "http", "streamable-http"])
    p.add_argument("--selftest", action="store_true")
    p.set_defaults(func=cmd_mcp)

    p = sub.add_parser("detect", help="detect the format of a file")
    p.add_argument("path", nargs="?")
    p.add_argument("--base64")
    p.add_argument("--filename")
    p.set_defaults(func=cmd_detect)

    p = sub.add_parser("validate", help="validate a file against a format's rules")
    p.add_argument("path")
    p.add_argument("--format", default="auto")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("fixture", help="export real sample files as fixtures")
    p.add_argument("formats", nargs="*")
    p.add_argument("--file", action="append", help="specific sample path (repeatable)")
    p.add_argument("--out", help="destination directory")
    p.add_argument("--all", action="store_true", help="export every format")
    p.set_defaults(func=cmd_fixture)

    p = sub.add_parser("list", help="list formats")
    p.add_argument("query", nargs="?")
    p.set_defaults(func=cmd_list)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
