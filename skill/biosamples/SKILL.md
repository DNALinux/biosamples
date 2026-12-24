---
name: biosamples
description: Reference corpus and tools for 106 bioinformatics file formats (FASTA, FASTQ, SAM/BAM, VCF/BCF, GFF/GTF, BED, SAMtools, PDB/mmCIF, mzML/mzXML, Newick/NEXUS/PhyloXML, MAF/PAF/PSL, GenBank/EMBL/UniProt, SDF/MOL2 and more). Use when asked to explain a bioinformatics file format, find real example files or test fixtures, identify/detect the format of an unknown file, or validate a file's structure. Provides real sample files, format walkthroughs with gotchas and sources, format detection with confidence, structural validation, and fixture export.
---

# biosamples

`biosamples` is a reference corpus: 106 format folders, each with real sample files and
a README containing a format background, a line-by-line/field-by-field walkthrough,
gotchas, provenance, and sources. The MCP tools expose this corpus for explanation,
detection, validation, and fixture export.

## When to use this skill

Use it when the user asks about a bioinformatics file format or real sample data:

- "What is a VCF gVCF / what does the FORMAT column mean / how is BED12 defined?"
- "Give me a real FASTQ/Newick/mzML example file for my parser tests" or "make test fixtures."
- "What format is this file / what are these bytes?" (detection with confidence and evidence).
- "Is this FASTQ/GenBank/GFF/SAM file structurally valid?" (validation).
- "Which format folder has BAM indexes / what variants exist?" (search and listing).

Do not use it for generic CSV/JSON/XML explanation unless the user is asking about the
bioinformatics folder or sample files themselves. For plain prose questions unrelated to
files, answer normally.

## Tools

Preferred MCP tools (names are `list_formats`, `search_formats`, `get_format`,
`list_samples`, `read_sample`, `detect_format`, `validate_file`, `export_fixture`,
`export_fixtures`):

1. `list_formats(query?, limit?)` — compact list of folders, titles, file counts.
2. `search_formats(query, limit?)` — full-text search of all READMEs; returns ranked
   matches with snippets.
3. `get_format(slug)` — full README markdown plus parsed `sections` (`format`, `gotchas`,
   `sources`), `provenance`, `references`, source links, and file list.
4. `list_samples(slug)` — every sample file in a format folder with path, size, sha256,
   kind, and compression.
5. `read_sample(slug, path, mode="auto", max_bytes=8192)` — text or hex preview of a
   sample. Use this to ground examples in real bytes instead of guessing.
6. `detect_format(content_base64?, path?, filename?)` — ranked candidate formats with
   confidence (`high`/`medium`/`low`), score, evidence, and title. `path` must be inside
   the work directory (`/work` in the container).
7. `validate_file(format_slug="auto", content_base64?, path?, filename?)` — structural
   checks returning `valid`, `errors`, `warnings`, `checks`, and `supported`. When
   `supported` is false, there is no structural validator: say so and compare the file
   with real samples instead of claiming validity.
8. `export_fixture(slug, path?, dest_dir="fixtures")` / `export_fixtures(slugs, dest_dir)`
   — copy real sample files into the work directory (mounted host volume) and return
   paths and sha256 hashes.

The same operations are available over REST if MCP is not connected: the container serves
the web app and API on port 8000 and MCP streamable HTTP at `/mcp`. REST endpoints are
`/api/formats`, `/api/formats/{slug}`, `/api/formats/{slug}/files`,
`/api/formats/{slug}/preview/{path}`, `POST /api/detect`, `POST /api/validate`,
`GET /api/fixtures?formats=a,b`, and `/healthz`.

## Workflows

### Explain a format
1. If the user gave a folder slug, call `get_format(slug)`. Otherwise call
   `search_formats(query)` or `list_formats(query)` to find the slug first.
2. Read the `format` section and cite its concrete rules; also check `gotchas` for
   variants and pitfalls relevant to the question.
3. When useful, call `list_samples` and `read_sample` to quote a real header or record
   from the corpus and explain those exact values.
4. Cite the links in the `sources` list. Do not invent format rules the README does not
   state; the README walkthrough is grounded in the files, and its `sources` are the
   references.

### Identify an unknown file
1. Call `detect_format` with the content (base64) or work-dir path and the filename if
   known. The filename extension is only a weak hint; content evidence matters.
2. Report the top candidate with its confidence and evidence, mention plausible
   alternatives when confidence is low, and link the format page
   (`/formats/{slug}` or slug for follow-up).
3. If needed, call `get_format(slug)` and `validate_file(format_slug=slug)` to confirm the
   structural fit. If detection returns only `txt`/low confidence, say the content is not
   distinctive rather than guessing.

### Validate a file
1. Call `validate_file` with the format slug (or `auto`). If the user's file is on the
   host, it must be mounted/placed in the container work directory (or sent as base64).
2. If `supported` is false, report that no structural validator exists for that format,
   mention the warning, and offer to compare with a real sample using `read_sample` or to
   export one with `export_fixture`.
3. If `errors` is non-empty, quote the failing checks with line/field details. List
   warnings separately; warnings are documented quirks of real files, not always errors.
4. Do not change the file; validation is read-only.

### Provide samples / fixtures
1. Use `list_samples(slug)` to pick file paths suited to the task; mention variants that
   matter (compressed, indexed, wrapped, phred encodings, etc.).
2. Use `read_sample` to show small excerpts directly in the answer.
3. Use `export_fixture(slug, path?)` or `export_fixtures(slugs)` to copy files into the
   work directory. Report the returned paths and hashes. In Docker, `/work` should be
   mounted to the user's directory. For a single file over REST, use
   `GET /api/formats/{slug}/files/{path}`; for a zip, use `/api/fixtures?formats=...`.

## Fallback when MCP tools are unavailable

The skill ships local copies of every README:

- `references/format-index.md` — generated table of all 106 folders, titles, file counts
  and summaries, with links to each format page.
- `references/formats/<slug>.md` — full README for each format (walkthrough, gotchas,
  sources, file list).

Read the index to find the slug, then read `references/formats/<slug>.md`. Report that
detection, validation and fixture export require the MCP server/container if those tools
are unavailable; do not fabricate detection results.

## Answer style

- Be concrete: use the field values, ASCII codes, offsets, line counts and example
  records from the README and the actual sample files.
- Distinguish facts about the current sample file from general spec rules; cite the
  format's `Sources` section for spec claims.
- State detection confidence and structural validation warnings honestly.
- Prefer linking to the format page `/formats/<slug>` when the user is browsing the app.
