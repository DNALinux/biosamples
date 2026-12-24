"""FastAPI web app + REST API; mounts the MCP streamable-HTTP app at /mcp."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from markdown_it import MarkdownIt

from . import catalog, config, service
from .mcp_server import create_mcp_server

PKG_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(PKG_DIR / "templates"))
STATIC_DIR = PKG_DIR / "static"

MD = MarkdownIt("commonmark", {"html": False}).enable("table")
TEMPLATES.env.filters["markdown"] = lambda text: MD.render(text or "")


def _sizeof(num: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(num) < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(num)} B"
            return f"{num:.1f} {unit}"
        num /= 1024
    return f"{num:.1f} GB"


TEMPLATES.env.filters["filesize"] = _sizeof


def _base_url(request: Request) -> str:
    return str(request.base_url).rstrip("/")


async def _read_upload(file: UploadFile) -> bytes:
    data = await file.read(service.MAX_UPLOAD_BYTES + 1)
    if len(data) > service.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"upload exceeds {service.MAX_UPLOAD_BYTES} bytes")
    return data


async def _extract_api_input(request: Request) -> tuple:
    """Return (data, filename, format_slug_or_None) from multipart or JSON."""
    ct = request.headers.get("content-type", "")
    qp = request.query_params
    fmt = qp.get("format") or qp.get("format_slug")
    if "multipart/form-data" in ct or "application/x-www-form-urlencoded" in ct:
        form = await request.form()
        file = form.get("file")
        if file is not None and hasattr(file, "read"):
            data = await file.read(service.MAX_UPLOAD_BYTES + 1)
            if len(data) > service.MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail=f"upload exceeds {service.MAX_UPLOAD_BYTES} bytes")
            filename = file.filename or form.get("filename")
            fmt = form.get("format") or form.get("format_slug") or fmt
            return data, filename, fmt
        if form.get("content_base64") is not None or form.get("path") is not None:
            data, fname = service.bytes_from_input(
                content_base64=form.get("content_base64"),
                path=form.get("path"),
                filename=form.get("filename"),
            )
            fmt = form.get("format") or form.get("format_slug") or fmt
            return data, fname, fmt
        raise HTTPException(status_code=400, detail="provide a multipart 'file', 'content_base64' or 'path'")
    if "application/json" in ct:
        try:
            payload = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"invalid JSON: {exc}") from exc
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="JSON body must be an object")
        fmt = payload.get("format") or payload.get("format_slug") or fmt
        data, fname = service.bytes_from_input(
            content_base64=payload.get("content_base64"),
            path=payload.get("path"),
            filename=payload.get("filename"),
        )
        return data, fname, fmt
    raw = await request.body()
    if not raw:
        raise HTTPException(status_code=400, detail="empty request body")
    if len(raw) > service.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"upload exceeds {service.MAX_UPLOAD_BYTES} bytes")
    return raw, qp.get("filename"), fmt


def create_app() -> FastAPI:
    app = FastAPI(
        title="biosamples",
        description="Reference corpus of bioinformatics file formats: docs, samples, detection, validation and fixtures.",
        version="0.1.0",
    )
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    def cat_or_400():
        try:
            return catalog.load_catalog()
        except catalog.CatalogError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    def get_fmt_or_404(slug: str) -> Dict[str, Any]:
        try:
            return catalog.get_format(slug)
        except catalog.CatalogError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    def sample_path_or_error(slug: str, relpath: str) -> Path:
        try:
            return catalog.resolve_sample_path(slug, relpath)
        except catalog.CatalogError as exc:
            msg = str(exc)
            raise HTTPException(status_code=404 if "not found" in msg else 400, detail=msg) from exc

    # --- HTML pages ---------------------------------------------------------

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request, q: Optional[str] = None):
        cat = cat_or_400()
        fmts = catalog.list_formats(query=q)
        return TEMPLATES.TemplateResponse(request, "index.html", {
            "formats": fmts,
            "q": q,
            "stats": catalog.stats(cat),
        })

    @app.get("/formats/{slug}", response_class=HTMLResponse)
    def format_page(request: Request, slug: str):
        f = get_fmt_or_404(slug)
        return TEMPLATES.TemplateResponse(request, "format.html", {"format": f})

    @app.get("/formats/{slug}/files/{relpath:path}")
    def download_sample(slug: str, relpath: str):
        get_fmt_or_404(slug)
        target = sample_path_or_error(slug, relpath)
        return FileResponse(target, filename=target.name, media_type="application/octet-stream")

    @app.get("/preview/{slug}/{relpath:path}", response_class=HTMLResponse)
    def preview_page(request: Request, slug: str, relpath: str, mode: str = "auto"):
        get_fmt_or_404(slug)
        sample_path_or_error(slug, relpath)
        if mode not in ("auto", "text", "hex"):
            mode = "auto"
        try:
            sample = catalog.read_sample(slug, relpath, mode=mode, max_bytes=16384)
        except catalog.CatalogError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return TEMPLATES.TemplateResponse(request, "preview.html", {
            "slug": slug,
            "sample": sample,
        })

    def _detect_page(request: Request, detect_result=None, validate_result=None,
                     selected_format: Optional[str] = None):
        all_formats = [{"slug": f["slug"], "title": f["title"]} for f in catalog.formats()]
        return TEMPLATES.TemplateResponse(request, "detect.html", {
            "detect_result": detect_result,
            "validate_result": validate_result,
            "selected_format": selected_format,
            "all_formats": all_formats,
            "request_base": _base_url(request),
        })

    @app.get("/detect", response_class=HTMLResponse)
    def detect_page(request: Request, format: Optional[str] = None):
        return _detect_page(request, selected_format=format)

    @app.post("/detect", response_class=HTMLResponse)
    async def detect_form(request: Request, file: UploadFile = File(...)):
        data = await _read_upload(file)
        try:
            res = service.run_detect(data, filename=file.filename)
        except service.InputError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return _detect_page(request, detect_result=res)

    @app.post("/validate", response_class=HTMLResponse)
    async def validate_form(request: Request, file: UploadFile = File(...),
                            format: str = Form("auto")):
        data = await _read_upload(file)
        try:
            res = service.run_validate(data, format_slug=format, filename=file.filename)
        except service.InputError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return _detect_page(request, validate_result=res, selected_format=format)

    # --- JSON API -----------------------------------------------------------

    @app.get("/healthz")
    def healthz():
        cat = cat_or_400()
        return {"status": "ok", "stats": catalog.stats(cat)}

    @app.get("/api/formats")
    def api_formats(q: Optional[str] = None, limit: int = 200):
        cat_or_400()
        return {"formats": catalog.list_formats(query=q, limit=max(1, min(limit, 500)))}

    @app.get("/api/search")
    def api_search(q: str, limit: int = 20):
        cat_or_400()
        return {"query": q, "results": catalog.search_formats(q, limit=max(1, min(limit, 100)))}

    @app.get("/api/formats/{slug}")
    def api_format(slug: str):
        get_fmt_or_404(slug)
        f = catalog.get_format(slug)
        return {
            "slug": f["slug"],
            "title": f["title"],
            "summary": f["summary"],
            "markdown": f["markdown"],
            "sections": f["sections"],
            "provenance": f["provenance"],
            "references": f["references"],
            "sources": f["sources"],
            "files": f["files"],
            "warnings": f.get("warnings", []),
        }

    @app.get("/api/formats/{slug}/files")
    def api_files(slug: str):
        get_fmt_or_404(slug)
        return catalog.list_samples(slug)

    @app.get("/api/formats/{slug}/preview/{relpath:path}")
    def api_preview(slug: str, relpath: str, mode: str = "auto", max_bytes: int = 8192):
        get_fmt_or_404(slug)
        try:
            return catalog.read_sample(slug, relpath, mode=mode, max_bytes=max_bytes)
        except catalog.CatalogError as exc:
            msg = str(exc)
            raise HTTPException(status_code=404 if "not found" in msg else 400, detail=msg) from exc

    @app.post("/api/detect")
    async def api_detect(request: Request):
        cat_or_400()
        try:
            data, filename, _ = await _extract_api_input(request)
            return service.run_detect(data, filename=filename)
        except service.InputError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/validate")
    async def api_validate(request: Request):
        cat_or_400()
        try:
            data, filename, fmt = await _extract_api_input(request)
            return service.run_validate(data, format_slug=fmt or "auto", filename=filename)
        except service.InputError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/fixtures")
    def api_fixtures_get(formats: str, files: Optional[str] = None):
        cat_or_400()
        slugs = [s.strip() for s in formats.split(",") if s.strip()]
        if not slugs:
            raise HTTPException(status_code=400, detail="formats query parameter is required")
        for s in slugs:
            get_fmt_or_404(s)
        try:
            zip_bytes = service.build_fixture_zip(slugs)
        except catalog.CatalogError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        name = "biosamples-fixtures.zip" if len(slugs) > 3 else f"biosamples-{'-'.join(slugs[:3])}.zip"
        return Response(zip_bytes, media_type="application/zip",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})

    @app.post("/api/fixtures")
    async def api_fixtures_post(request: Request):
        cat_or_400()
        try:
            payload = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"invalid JSON: {exc}") from exc
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="JSON body must be an object")
        slugs = payload.get("formats") or payload.get("slugs")
        if isinstance(slugs, str):
            slugs = [s.strip() for s in slugs.split(",") if s.strip()]
        if not slugs or not isinstance(slugs, list):
            raise HTTPException(status_code=400, detail="'formats' must be a non-empty list")
        for s in slugs:
            get_fmt_or_404(s)
        files = payload.get("files")
        try:
            zip_bytes = service.build_fixture_zip(slugs, files=files)
        except catalog.CatalogError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return Response(zip_bytes, media_type="application/zip",
                        headers={"Content-Disposition": 'attachment; filename="biosamples-fixtures.zip"'})

    return app


def create_asgi_app():
    """Return a Starlette ASGI app with FastAPI at / and MCP at /mcp."""
    from starlette.applications import Starlette
    from starlette.routing import Mount
    from mcp.server.transport_security import TransportSecuritySettings

    fastapi_app = create_app()
    mcp = create_mcp_server()
    mcp.settings.streamable_http_path = "/"
    mcp.settings.transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=False
    )
    mcp_app = mcp.streamable_http_app()

    @asynccontextmanager
    async def lifespan(app):
        async with mcp.session_manager.run():
            yield

    outer = Starlette(
        routes=[
            Mount("/mcp", app=mcp_app),
            Mount("/", app=fastapi_app),
        ],
        lifespan=lifespan,
    )

    class NormalizeMCPPath:
        """Accept both /mcp and /mcp/ for the mounted streamable-HTTP app."""
        def __init__(self, app):
            self.app = app

        async def __call__(self, scope, receive, send):
            if scope.get("type") in ("http", "websocket") and scope.get("path") == "/mcp":
                scope = dict(scope)
                scope["path"] = "/mcp/"
                scope["raw_path"] = b"/mcp/"
            await self.app(scope, receive, send)

    return NormalizeMCPPath(outer)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(create_asgi_app(), host="0.0.0.0", port=8000)
