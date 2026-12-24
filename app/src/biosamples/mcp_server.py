"""MCP server exposing biosamples tools over stdio and streamable HTTP."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

from . import catalog, config
from . import service

INSTRUCTIONS = (
    "biosamples is a reference corpus of 106 bioinformatics file formats with real "
    "sample files and detailed format walkthroughs. Use list_formats/get_format to "
    "explain a format, list_samples/read_sample to inspect real examples, "
    "detect_format to identify an unknown file, validate_file for structural checks, "
    "and export_fixture(s) to copy real samples for tests or demos. Always state "
    "confidence for detection and cite the format's Sources section."
)


def create_mcp_server() -> FastMCP:
    mcp = FastMCP("biosamples", instructions=INSTRUCTIONS)

    @mcp.tool()
    def list_formats(query: Optional[str] = None, limit: int = 200) -> List[Dict[str, Any]]:
        """List formats in the corpus, optionally filtered by a text query."""
        return catalog.list_formats(query=query, limit=limit)

    @mcp.tool()
    def search_formats(query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Full-text search across all format READMEs, returning ranked matches with snippets."""
        return catalog.search_formats(query, limit=limit)

    @mcp.tool()
    def get_format(slug: str) -> Dict[str, Any]:
        """Get the full documentation for a format: summary, format walkthrough,
        gotchas, sources, provenance, and its sample file list."""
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

    @mcp.tool()
    def list_samples(slug: str) -> Dict[str, Any]:
        """List real sample files available for a format with sizes and hashes."""
        return catalog.list_samples(slug)

    @mcp.tool()
    def read_sample(slug: str, path: str, mode: str = "auto", max_bytes: int = 8192) -> Dict[str, Any]:
        """Read a preview of one sample file (text or hex dump). The path is relative
        to the format folder, as returned by list_samples."""
        return catalog.read_sample(slug, path, mode=mode, max_bytes=max_bytes)

    @mcp.tool()
    def detect_format(content_base64: Optional[str] = None,
                      path: Optional[str] = None,
                      filename: Optional[str] = None) -> Dict[str, Any]:
        """Identify the format of a file from base64 content or from a path inside the
        work directory. Returns ranked candidates with confidence and evidence."""
        data, fname = service.bytes_from_input(content_base64=content_base64,
                                               path=path, filename=filename)
        return service.run_detect(data, filename=fname)

    @mcp.tool()
    def validate_file(format_slug: str = "auto",
                      content_base64: Optional[str] = None,
                      path: Optional[str] = None,
                      filename: Optional[str] = None) -> Dict[str, Any]:
        """Run structural checks on a file for a given format (or the detected format
        when format_slug='auto'). Content comes from base64 or a work-dir path."""
        data, fname = service.bytes_from_input(content_base64=content_base64,
                                               path=path, filename=filename)
        return service.run_validate(data, format_slug=format_slug, filename=fname)

    @mcp.tool()
    def export_fixture(slug: str, path: Optional[str] = None,
                       dest_dir: str = "fixtures") -> Dict[str, Any]:
        """Copy one sample (or all samples for the format when path is omitted) into
        the work directory (default /work or BIOSAMPLES_WORK) for use as test fixtures."""
        files = {slug: [path]} if path else None
        return service.export_fixtures([slug], dest_dir=dest_dir, files=files)

    @mcp.tool()
    def export_fixtures(slugs: List[str], dest_dir: str = "fixtures") -> Dict[str, Any]:
        """Copy all sample files for several formats into the work directory."""
        return service.export_fixtures(slugs, dest_dir=dest_dir)

    return mcp


def main(transport: str = "stdio") -> None:
    mcp = create_mcp_server()
    if transport == "stdio":
        mcp.run(transport="stdio")
    elif transport in ("http", "streamable-http"):
        mcp.settings.host = "0.0.0.0"
        mcp.settings.port = 8001
        mcp.run(transport="streamable-http")
    else:
        raise ValueError(f"unknown MCP transport: {transport}")


if __name__ == "__main__":
    main()
