"""Structural validators for corpus formats, using standard library plus optional h5py."""

from __future__ import annotations

import bz2
import csv
import gzip
import io
import re
import sqlite3
import struct
import tempfile
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


class Result:
    def __init__(self, slug: str):
        self.slug = slug
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.checks: List[Dict[str, Any]] = []

    def ok(self, name: str, detail: str = "") -> None:
        self.checks.append({"name": name, "ok": True, "detail": detail})

    def fail(self, name: str, detail: str) -> None:
        self.checks.append({"name": name, "ok": False, "detail": detail})
        self.errors.append(f"{name}: {detail}")

    def warn(self, name: str, detail: str) -> None:
        self.checks.append({"name": name, "ok": True, "detail": detail, "warning": True})
        self.warnings.append(f"{name}: {detail}")

    def as_dict(self) -> Dict[str, Any]:
        return {
            "format": self.slug,
            "supported": True,
            "valid": not self.errors,
            "errors": self.errors,
            "warnings": self.warnings,
            "checks": self.checks,
        }


def _text(data: bytes) -> str:
    return data.decode("utf-8", errors="replace").lstrip("\ufeff")


def _nonempty_lines(text: str) -> List[str]:
    return [l for l in text.splitlines() if l.strip()]


# --- generic containers -----------------------------------------------------

def _validate_png(data: bytes, r: Result) -> None:
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        r.fail("signature", "missing PNG signature")
        return
    r.ok("signature", "PNG 8-byte signature")
    pos = 8
    types = []
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            r.fail("chunk", f"truncated {ctype.decode('latin-1')} chunk at offset {pos}")
            return
        body = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        calc_crc = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if stored_crc != calc_crc:
            r.fail("crc", f"CRC mismatch in {ctype.decode('latin-1')} chunk")
        types.append(ctype)
        pos += 12 + length
        if ctype == b"IEND":
            break
    if types and types[0] != b"IHDR":
        r.fail("chunks", "first chunk is not IHDR")
    if b"IEND" not in types:
        r.fail("chunks", "missing IEND chunk")
    if not r.errors:
        r.ok("chunks", f"{len(types)} chunks, IHDR first and IEND present, CRCs valid")
    if pos < len(data):
        r.warn("trailing", f"{len(data) - pos} bytes after IEND")


def _validate_bgzf(data: bytes, r: Result) -> None:
    pos = 0
    blocks = 0
    while pos < len(data):
        if data[pos:pos + 2] != b"\x1f\x8b":
            r.fail("block", f"not a gzip header at offset {pos}")
            return
        if pos + 18 > len(data) or not (data[pos + 3] & 4) or data[pos + 12:pos + 14] != b"BC":
            r.fail("block", f"missing BGZF BC extra field at offset {pos}")
            return
        bsize = struct.unpack("<H", data[pos + 16:pos + 18])[0] + 1
        block = data[pos:pos + bsize]
        if len(block) != bsize:
            r.fail("truncated", f"block at offset {pos} truncated ({len(block)} of {bsize})")
            return
        if block[-8:-4] == b"\x00\x00\x00\x00":
            pass
        try:
            gzip.decompress(block)
        except Exception as exc:
            r.fail("decompress", f"block {blocks} at offset {pos}: {exc}")
            return
        pos += bsize
        blocks += 1
    r.ok("blocks", f"{blocks} BGZF blocks decompress cleanly")
    # verify .gzi-like final empty block if present
    if data.endswith(b"\x1f\x8b\x08\x04\x00\x00\x00\x00\x00\xff\x06\x00BC\x02\x00\x1b\x00\x03\x00\x00\x00\x00\x00\x00\x00\x00\x00"):
        r.ok("eof", "28-byte empty BGZF EOF block present")


def _validate_gzip_integrity(data: bytes, r: Result) -> Optional[bytes]:
    try:
        inner = gzip.decompress(data)
        r.ok("gzip", f"gzip stream decompresses to {len(inner)} bytes")
        return inner
    except Exception as exc:
        r.fail("gzip", str(exc))
        return None


def _validate_zip(data: bytes, r: Result) -> Optional[zipfile.ZipFile]:
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
        bad = zf.testzip()
        if bad:
            r.fail("zip", f"CRC error in member {bad}")
            return None
        r.ok("zip", f"{len(zf.namelist())} members, CRCs valid")
        return zf
    except Exception as exc:
        r.fail("zip", str(exc))
        return None


def _validate_sqlite(data: bytes, r: Result) -> None:
    if not data.startswith(b"SQLite format 3\x00"):
        r.fail("signature", "missing SQLite 3 header")
        return
    r.ok("signature", "SQLite 3 header")
    with tempfile.NamedTemporaryFile(suffix=".db") as tf:
        tf.write(data)
        tf.flush()
        try:
            con = sqlite3.connect(f"file:{tf.name}?mode=ro", uri=True)
            res = con.execute("PRAGMA integrity_check").fetchall()
            tables = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            con.close()
            if res and res[0][0] != "ok":
                r.fail("integrity", str(res[:3]))
            else:
                r.ok("integrity", f"PRAGMA integrity_check ok; {len(tables)} tables")
        except Exception as exc:
            r.fail("sqlite", str(exc))


def _validate_hdf5(data: bytes, r: Result, expected: str) -> None:
    if not data.startswith(b"\x89HDF\r\n\x1a\n"):
        r.fail("signature", "missing HDF5 signature")
        return
    try:
        import h5py
    except Exception:
        r.warn("h5py", "HDF5 signature present; h5py not installed for deep validation")
        return
    try:
        with h5py.File(io.BytesIO(data), "r") as h:
            keys = set(h.keys())
            r.ok("hdf5", f"HDF5 opens; root keys: {', '.join(sorted(keys)[:8])}")
            if expected == "mz5":
                if not ({"Run", "CVParam"} & keys):
                    r.fail("mz5", "missing expected mz5 root datasets (Run/CVParam)")
            elif expected == "mzmlb":
                if "mzML" not in keys:
                    r.fail("mzmlb", "missing /mzML dataset")
            elif expected == "anndata":
                if not ({"obs", "var"} <= keys or {"obs", "var", "X"} <= keys or "X" in keys):
                    r.fail("anndata", "missing obs/var/X datasets")
                elif "X" not in keys:
                    r.warn("anndata", "no X matrix stored; only obs/var metadata present")
    except Exception as exc:
        r.fail("hdf5", str(exc))


def _validate_xlsx(data: bytes, r: Result) -> None:
    zf = _validate_zip(data, r)
    if not zf:
        return
    names = zf.namelist()
    if "xl/workbook.xml" not in names:
        r.fail("workbook", "missing xl/workbook.xml")
    else:
        try:
            ET.fromstring(zf.read("xl/workbook.xml"))
            r.ok("workbook", "xl/workbook.xml is well-formed XML")
        except Exception as exc:
            r.fail("workbook", f"xl/workbook.xml invalid XML: {exc}")
    if "xl/sharedStrings.xml" in names:
        try:
            ET.fromstring(zf.read("xl/sharedStrings.xml"))
            r.ok("sharedStrings", "xl/sharedStrings.xml is well-formed XML")
        except Exception as exc:
            r.fail("sharedStrings", f"sharedStrings invalid XML: {exc}")


# --- XML ---------------------------------------------------------------------

XML_EXPECTED = {
    "mzml": {"indexedmzML", "mzML"},
    "mzxml": {"mzXML"},
    "mzidentml": {"MzIdentML"},
    "pepxml": {"msms_pipeline_analysis"},
    "protxml": {"protein_summary"},
    "phyloxml": {"phyloxml"},
    "nexml": {"nexml"},
    "seqxml": {"seqXML"},
    "sbml": {"sbml"},
    "biopax": {"RDF"},
    "interproscan": {"protein-matches"},
    "kegg": {"pathway"},
    "blast": {"BlastOutput", "BlastOutput2"},
    "uniprot": {"uniprot"},
    "entrez": {"eInfoResult", "eLinkResult", "eFetchResult", "BioSampleSet", "BioSample",
               "ENTRY", "pmc-articleset"},
}


def _local(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def _validate_xml(data: bytes, slug: str, r: Result) -> None:
    try:
        root = ET.fromstring(data)
    except Exception as exc:
        r.fail("xml", f"not well-formed XML: {exc}")
        return
    tag = _local(root.tag)
    r.ok("xml", f"well-formed XML; root <{tag}>")
    expected = XML_EXPECTED.get(slug)
    if expected and tag not in expected:
        r.fail("root", f"root <{tag}> does not match expected {sorted(expected)}")


def _validate_mztab(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = _nonempty_lines(text)
    if not lines:
        r.fail("empty", "no lines")
        return
    prefixes = {"MTD", "PRH", "PRT", "PEH", "PEP", "PSH", "PSM", "COM", "COMH",
                "SMH", "SML", "SEH", "SEL", "STH", "STL"}
    bad = [l for l in lines if not l.startswith("MTD") and l.split("\t")[0] not in prefixes and not l.startswith("#")]
    if not any(l.startswith("MTD") for l in lines):
        r.fail("mztab", "no MTD header lines")
    elif bad:
        r.fail("rows", f"{len(bad)} lines without a recognised mzTab prefix, e.g. {bad[0][:60]}")
    else:
        r.ok("records", f"{len(lines)} lines with recognised mzTab section prefixes")


def _validate_cdao(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.lstrip().startswith("@prefix"):
        r.fail("prefix", "Turtle document does not start with @prefix")
        return
    r.ok("prefix", "Turtle @prefix declarations present")
    if "@base" not in text:
        r.warn("base", "no @base declaration; relative IRIs depend on parser base")
    if "has_Value" not in text and "CDAO" not in text:
        r.fail("content", "no CDAO/obo terms found")


# --- sequence formats --------------------------------------------------------

def _validate_fastq(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not lines:
        r.fail("empty", "empty FASTQ")
        return
    i = 0
    records = 0
    wrapped = 0
    while i < len(lines):
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i >= len(lines):
            break
        if not lines[i].startswith("@"):
            r.fail("record", f"line {i + 1}: record does not start with '@'")
            return
        i += 1
        seq_parts = []
        while i < len(lines) and not lines[i].startswith("+"):
            seq_parts.append(lines[i].strip())
            i += 1
        if i >= len(lines):
            r.fail("record", f"record {records + 1}: missing '+' separator")
            return
        if len(seq_parts) > 1:
            wrapped += 1
        seq = "".join(seq_parts)
        i += 1
        qual_parts = []
        qlen = 0
        while i < len(lines) and qlen < len(seq):
            qual_parts.append(lines[i].rstrip("\r\n"))
            qlen += len(qual_parts[-1])
            i += 1
        qual = "".join(qual_parts)
        if qlen != len(seq):
            r.fail("length", f"record {records + 1}: sequence {len(seq)} vs quality {qlen}")
            return
        if len(qual_parts) > 1:
            wrapped += 1
        if not re.fullmatch(r"[A-Za-z*.\-=N]+", seq):
            r.warn("sequence", f"record {records + 1}: unusual sequence characters")
        records += 1
    if records == 0:
        r.fail("records", "no FASTQ records found")
    else:
        detail = f"{records} records with matching sequence/quality lengths"
        if wrapped:
            detail += f"; {wrapped} wrapped lines"
        r.ok("records", detail)


def _validate_fasta(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    headers = [l for l in lines if l.startswith(">")]
    if not headers:
        r.fail("header", "no '>' header lines")
        return
    seq_lines = [l.strip() for l in lines if l.strip() and not l.startswith(">")]
    if not seq_lines:
        r.fail("sequence", "no sequence lines")
        return
    bad = [l for l in seq_lines[:200] if not re.fullmatch(r"[A-Za-z*.\-]+", l)]
    if bad:
        r.fail("sequence", f"unexpected characters in sequence line: {bad[0][:40]}")
        return
    r.ok("records", f"{len(headers)} records, {len(seq_lines)} sequence lines")


def _validate_qual(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    records = 0
    i = 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        if not lines[i].startswith(">"):
            r.fail("record", f"line {i + 1}: expected '>' header")
            return
        i += 1
        vals = []
        while i < len(lines) and not lines[i].startswith(">"):
            vals.extend(lines[i].split())
            i += 1
        if not vals:
            r.fail("values", f"record {records + 1}: no quality values")
            return
        if not all(re.fullmatch(r"\d+", v) for v in vals):
            r.fail("values", f"record {records + 1}: non-integer quality value")
            return
        records += 1
    if not records:
        r.fail("records", "no QUAL records")
    else:
        r.ok("records", f"{records} records of space-separated integer quality values")


def _validate_a2m(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not any(l.startswith(">") for l in lines):
        r.fail("header", "no '>' header lines")
        return
    seqs = [l.strip() for l in lines if l.strip() and not l.startswith(">")]
    if not seqs:
        r.fail("sequence", "no sequence lines")
        return
    lens = {len(s) for s in seqs}
    if len(lens) > 1:
        r.warn("lengths", f"sequence lengths differ: {sorted(lens)[:5]}")
    if not any("." in s for s in seqs):
        r.warn("gaps", "no '.' insertion-gap characters found in A2M")
    r.ok("records", f"{sum(1 for l in lines if l.startswith('>'))} records, {len(seqs)} lines")


def _validate_pir(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not lines or not re.match(r"^>[A-Za-z0-9]{1,4};", lines[0]):
        r.fail("header", "missing PIR >XX;identifier header")
        return
    seq_lines = [l.strip() for l in lines if l.strip() and not l.startswith(">")]
    # description lines are the first non-header line after each header
    star = any(l.endswith("*") for l in seq_lines)
    if not star:
        r.warn("terminator", "no sequence line ending with '*'")
    r.ok("records", f"{sum(1 for l in lines if l.startswith('>'))} PIR records")


def _validate_saf(data: bytes, r: Result) -> None:
    text = _text(data)
    block_lens = []
    cur = set()
    count = 0
    for raw in text.splitlines():
        if not raw.strip():
            continue
        if raw.strip() == "#":
            if cur and len(cur) > 1:
                r.fail("lengths", f"aligned block lengths differ: {sorted(cur)[:5]}")
                return
            if cur:
                block_lens.append(next(iter(cur)))
            cur = set()
            continue
        if raw.startswith("#"):
            continue
        m = re.match(r"^(\S+)\s{2,}(.+)$", raw)
        if not m:
            r.fail("row", f"row not in SAF layout: {raw[:50]}")
            return
        cur.add(len(m.group(2).strip()))
        count += 1
    if cur and len(cur) > 1:
        r.fail("lengths", f"aligned block lengths differ: {sorted(cur)[:5]}")
        return
    if cur:
        block_lens.append(next(iter(cur)))
    if count < 2:
        r.fail("rows", "fewer than 2 alignment rows")
        return
    r.ok("rows", f"{count} rows in {len(block_lens)} blocks; block lengths {block_lens[:8]}")


# --- alignments --------------------------------------------------------------

def _validate_sam(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    data_rows = 0
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if line.startswith("@"):
            continue
        cols = line.split("\t")
        if len(cols) < 11:
            r.fail("row", f"line {i + 1}: {len(cols)} fields, SAM needs >= 11")
            return
        if not cols[1].isdigit() or not cols[3].isdigit() or not cols[4].isdigit():
            r.fail("row", f"line {i + 1}: FLAG/POS/MAPQ not numeric")
            return
        if not re.fullmatch(r"\*|[0-9]+[MIDNSHP=X](?:[0-9]+[MIDNSHP=X])*", cols[5]):
            r.fail("cigar", f"line {i + 1}: invalid CIGAR {cols[5][:30]}")
            return
        data_rows += 1
    if not data_rows:
        r.warn("records", "no alignment records (header-only SAM)")
    else:
        r.ok("records", f"{data_rows} alignment records with 11+ fields")


def _validate_bam(data: bytes, r: Result) -> None:
    if data[:2] == b"\x1f\x8b":
        try:
            inner = gzip.decompress(data)
        except Exception as exc:
            r.fail("bgzf", f"cannot decompress BAM: {exc}")
            return
        if not data[12:14] == b"BC":
            r.warn("bgzf", "BAM gzip stream has no BGZF BC field")
    else:
        inner = data
    if not inner.startswith(b"BAM\x01"):
        r.fail("magic", "decompressed content does not start with BAM\\x01")
        return
    r.ok("magic", "BAM\\x01 signature")
    if len(inner) < 12:
        r.fail("header", "truncated BAM header")
        return
    l_text = struct.unpack("<I", inner[4:8])[0]
    if len(inner) < 12 + l_text:
        r.fail("header", "BAM header text length exceeds file size")
        return
    if l_text == 0:
        r.ok("header", "BAM header has no text (l_text = 0)")
    elif not inner[8:8 + l_text].endswith(b"\x00"):
        r.warn("header", f"BAM header text ({l_text} bytes) is not NUL-terminated")
    else:
        r.ok("header", f"BAM header text {l_text} bytes")


def _validate_cram(data: bytes, r: Result) -> None:
    if not data.startswith(b"CRAM"):
        r.fail("magic", "missing CRAM magic")
        return
    if len(data) < 26:
        r.fail("header", "truncated CRAM header")
        return
    major = data[4]
    minor = data[5]
    r.ok("magic", f"CRAM {major}.{minor} signature")


def _validate_bcf(data: bytes, r: Result) -> None:
    if data[:2] == b"\x1f\x8b":
        try:
            inner = gzip.decompress(data)
        except Exception as exc:
            r.fail("compression", f"cannot decompress BCF: {exc}")
            return
    else:
        inner = data
    if inner[:4] not in (b"BCF\x02\x01", b"BCF\x02\x02", b"BCF\x02\x03", b"BCF\x02"):
        if not inner.startswith(b"BCF\x02"):
            r.fail("magic", "missing BCF\\x02 magic")
            return
    r.ok("magic", "BCF 2 magic")
    if len(inner) >= 9:
        l_text = struct.unpack("<I", inner[5:9])[0]
        header = inner[9:9 + l_text]
        if b"##fileformat=VCF" not in header:
            r.fail("header", "BCF header text lacks ##fileformat=VCF")
        elif not header.endswith(b"\x00"):
            r.warn("header", "BCF header not NUL-terminated")
        else:
            r.ok("header", f"BCF header text {l_text} bytes")


def _validate_vcf(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not lines or not (lines[0].startswith("##fileformat=VCF") or lines[0].startswith("##format=VCR")):
        r.fail("header", "missing ##fileformat=VCF first line")
        return
    if not lines[0].startswith("##fileformat=VCF"):
        r.warn("header", f"non-standard header line {lines[0]!r}; expected ##fileformat=VCF")
    else:
        r.ok("header", lines[0])
    chrom_line = next((l for l in lines if l.startswith("#CHROM")), None)
    if not chrom_line:
        r.warn("columns", "no #CHROM header line")
        ncols = None
    else:
        ncols = len(chrom_line.rstrip("\t").split("\t"))
        if ncols < 8:
            r.fail("columns", f"#CHROM line has {ncols} columns (need >= 8)")
            return
    rows = 0
    for i, line in enumerate(lines, 1):
        if not line or line.startswith("#"):
            continue
        cols = line.rstrip("\t").split("\t")
        if len(cols) < 8 or (ncols and len(cols) != ncols):
            r.fail("row", f"line {i}: {len(cols)} columns (expected {ncols or '>=8'})")
            return
        if not cols[1].isdigit():
            r.fail("pos", f"line {i}: POS is not an integer")
            return
        rows += 1
    r.ok("records", f"{rows} variant records")


def _validate_gff(data: bytes, r: Result, gtf: bool = False) -> None:
    text = _text(data)
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 9:
            r.fail("columns", f"line {i}: {len(cols)} tab columns, expected 9")
            return
        if not cols[3].isdigit() or not cols[4].isdigit():
            r.fail("coords", f"line {i}: start/end are not integers")
            return
        if cols[6] not in "+-?.":
            r.fail("strand", f"line {i}: invalid strand {cols[6]!r}")
            return
        if cols[7] not in "012.":
            r.fail("phase", f"line {i}: invalid phase {cols[7]!r}")
            return
        if gtf and not re.search(r'\b(?:gene_id|transcript_id)\s+"', cols[8]):
            r.fail("attributes", f"line {i}: GTF line lacks gene_id/transcript_id attributes")
            return
        rows += 1
    if not rows:
        r.fail("records", "no feature rows")
    else:
        r.ok("records", f"{rows} feature rows with 9 valid columns")


def _validate_bed(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith(("#", "track", "browser")):
            continue
        cols = line.split("\t")
        if len(cols) < 3:
            cols = line.split()
        if len(cols) < 3:
            r.fail("columns", f"line {i}: {len(cols)} columns, BED needs >= 3")
            return
        if not cols[1].isdigit() or not cols[2].isdigit():
            r.fail("coords", f"line {i}: start/end are not integers")
            return
        if int(cols[1]) > int(cols[2]):
            r.fail("coords", f"line {i}: start > end")
            return
        rows += 1
    if not rows:
        r.fail("records", "no BED rows")
    else:
        r.ok("records", f"{rows} BED rows")


def _validate_bedgraph(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith(("#", "track", "browser")):
            continue
        cols = line.split("\t")
        if len(cols) != 4:
            r.fail("columns", f"line {i}: {len(cols)} columns, bedGraph needs 4")
            return
        try:
            int(cols[1]); int(cols[2]); float(cols[3])
        except ValueError:
            r.fail("fields", f"line {i}: start/end/value must be numeric")
            return
        rows += 1
    if not rows:
        r.fail("records", "no bedGraph rows")
    else:
        r.ok("records", f"{rows} bedGraph rows")


def _validate_bedpe(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith(("#", "track", "browser")):
            continue
        cols = line.split("\t")
        if len(cols) < 6:
            cols = line.split()
        if len(cols) < 6:
            r.fail("columns", f"line {i}: {len(cols)} columns, BEDPE needs >= 6")
            return
        try:
            int(cols[1]); int(cols[2])
        except ValueError:
            r.fail("coords", f"line {i}: coordinate fields are not integers")
            return
        if not cols[0].startswith("#") and not (len(cols) >= 7 and cols[2].isdigit() and cols[3] and not cols[0].startswith("chrome")):
            pass
        rows += 1
    if not rows:
        r.fail("records", "no BEDPE rows")
    else:
        r.ok("records", f"{rows} BEDPE rows")


def _validate_peaks(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith(("#", "track", "browser")):
            continue
        f = line.split()
        if len(f) not in (9, 10, 15):
            r.fail("columns", f"line {i}: {len(f)} fields, peak format needs 9, 10 or 15")
            return
        try:
            int(f[1]); int(f[2]); float(f[4]); float(f[6])
        except ValueError:
            r.fail("fields", f"line {i}: coordinate/score/signal not numeric")
            return
        rows += 1
    if not rows:
        r.fail("records", "no peak rows")
    else:
        r.ok("records", f"{rows} peak rows")


def _validate_wig(data: bytes, r: Result) -> None:
    text = _text(data)
    mode = None
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith(("#", "track", "browser")):
            continue
        if s.startswith("fixedStep"):
            if "chrom=" not in s or "start=" not in s:
                r.fail("declaration", f"line {i}: fixedStep needs chrom/start")
                return
            mode = "fixed"
            continue
        if s.startswith("variableStep"):
            if "chrom=" not in s:
                r.fail("declaration", f"line {i}: variableStep needs chrom")
                return
            mode = "variable"
            continue
        if mode == "fixed":
            if not re.fullmatch(r"-?\d+(?:\.\d+)?", s):
                r.fail("value", f"line {i}: invalid fixedStep value")
                return
        elif mode == "variable":
            if len(s.split()) != 2:
                r.fail("value", f"line {i}: variableStep needs position and value")
                return
        else:
            # bedGraph section inside a wig file
            cols = s.split()
            if len(cols) != 4:
                r.fail("row", f"line {i}: unrecognised Wiggle line")
                return
        rows += 1
    if not rows:
        r.fail("records", "no Wiggle data rows")
    else:
        r.ok("records", f"{rows} Wiggle data rows ({mode or 'bedGraph'} mode)")


def _validate_gfa(data: bytes, r: Result) -> None:
    text = _text(data)
    counts = {"H": 0, "S": 0, "L": 0, "P": 0}
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        cols = line.split("\t")
        tag = cols[0]
        if tag not in counts:
            if tag.startswith("#"):
                continue
            r.fail("line", f"line {i}: unknown GFA record type {tag!r}")
            return
        if tag == "S" and len(cols) < 3:
            r.fail("segment", f"line {i}: S needs name and sequence")
            return
        if tag == "L" and len(cols) < 6:
            r.fail("link", f"line {i}: L needs 6 tab fields")
            return
        counts[tag] += 1
    if counts["S"] + counts["L"] + counts["P"] == 0:
        r.fail("records", "no GFA S/L/P records")
    else:
        r.ok("records", f"S={counts['S']} L={counts['L']} P={counts['P']} H={counts['H']}")


def _validate_paf(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        cols = line.split("\t")
        if len(cols) < 12:
            r.fail("columns", f"line {i}: {len(cols)} fields, PAF needs >= 12")
            return
        try:
            for j in (1, 2, 3, 6, 7, 8, 9, 10, 11):
                int(cols[j])
        except ValueError:
            r.fail("fields", f"line {i}: numeric PAF column is not an integer")
            return
        if cols[4] not in "+-":
            r.fail("strand", f"line {i}: invalid strand {cols[4]!r}")
            return
        rows += 1
    if not rows:
        r.fail("records", "no PAF rows")
    else:
        r.ok("records", f"{rows} PAF rows")


def _validate_maf(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not any(l.startswith("##maf") for l in lines[:5]):
        r.fail("header", "missing ##maf header")
        return
    blocks = 0
    in_block = False
    seqs = 0
    for i, line in enumerate(lines, 1):
        if line.startswith("a") and (len(line) == 1 or line[1].isspace()):
            blocks += 1
            in_block = True
        elif line.startswith("s ") and in_block:
            if len(line.split()) < 7:
                r.fail("score", f"line {i}: s line has too few fields")
                return
            seqs += 1
    r.ok("blocks", f"{blocks} alignment blocks, {seqs} s lines")


def _validate_chain(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    chains = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split()
        if cols[0] == "chain":
            chains += 1
            if len(cols) != 13:
                r.fail("header", f"line {i}: chain header has {len(cols)} fields, expected 13")
                return
            continue
        if len(cols) not in (1, 3, 4) or not cols[0].isdigit() or not all(c.lstrip("-").isdigit() for c in cols[1:]):
            r.fail("row", f"line {i}: invalid chain alignment row")
            return
        rows += 1
    if not chains:
        r.fail("header", "no chain headers found")
    else:
        r.ok("records", f"{chains} chains, {rows} alignment rows")


def _validate_net(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]
    if not lines:
        r.fail("empty", "no net lines")
        return
    top = [l for l in lines if l.startswith("net ")]
    if not top:
        r.fail("header", "no 'net' header lines")
        return
    bad = [l for l in lines if l.split()[0] not in ("net", "fill", "gap", "dup")]
    if bad:
        r.fail("row", f"unknown net line type: {bad[0][:40]}")
    else:
        r.ok("records", f"{len(top)} net entries, {len(lines)} lines")


def _validate_psl(data: bytes, r: Result) -> None:
    text = _text(data)
    rows = 0
    lines = text.splitlines()
    sep_idx = next((i for i, l in enumerate(lines) if l.startswith("---")), None)
    data_lines = lines[sep_idx + 1:] if sep_idx is not None else lines
    for i, line in enumerate(data_lines, (sep_idx + 2) if sep_idx is not None else 1):
        if not line.strip() or line.startswith(("#", "psLayout")):
            continue
        cols = line.split("\t") if "\t" in line else line.split()
        if len(cols) not in (17, 18, 21, 23):
            r.fail("columns", f"line {i}: {len(cols)} fields, PSL has 17 or 21 (+extras)")
            return
        try:
            check_idx = [0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 14, 15, 16, 17]
            for j in check_idx:
                if j < len(cols):
                    int(cols[j])
        except ValueError:
            r.fail("fields", f"line {i}: numeric PSL column not integer")
            return
        rows += 1
    if not rows:
        r.warn("records", "header-only PSL file (no alignment rows)")
    else:
        r.ok("records", f"{rows} PSL rows")


def _validate_axt(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = [l for l in text.splitlines() if l.strip()]
    blocks = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("#"):
            i += 1
            continue
        cols = line.split()
        if len(cols) < 9:
            r.fail("header", f"line {i + 1}: AXT block header has {len(cols)} fields, expected 9+")
            return
        blocks += 1
        i += 1
        if i + 1 >= len(lines):
            r.fail("block", f"block {blocks}: missing sequence lines")
            return
        s1, s2 = lines[i].strip(), lines[i + 1].strip()
        if not re.fullmatch(r"[A-Za-z\-.*]+", s1) or not re.fullmatch(r"[A-Za-z\-.*]+", s2):
            r.fail("block", f"block {blocks}: sequence lines contain unexpected characters")
            return
        if len(s1) != len(s2):
            r.warn("block", f"block {blocks}: sequence lines differ in length")
        i += 2
    if not blocks:
        r.fail("records", "no AXT blocks")
    else:
        r.ok("records", f"{blocks} AXT alignment blocks")


# --- trees / alignments ------------------------------------------------------

def _validate_newick(data: bytes, r: Result) -> None:
    text = _text(data).strip()
    if not text or not text.endswith(";"):
        r.fail("terminator", "Newick tree must end with ';'")
        return
    depth = 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                r.fail("syntax", "unbalanced ')'")
                return
    if depth != 0:
        r.fail("syntax", "unbalanced '('")
        return
    if re.search(r":\s*;", text) or re.search(r",\s*,", text):
        r.fail("syntax", "empty branch length or empty taxon")
        return
    r.ok("syntax", "balanced parentheses and terminating ';'")


def _validate_nexus(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.lstrip().startswith("#NEXUS"):
        r.fail("header", "missing #NEXUS header")
        return
    begins = len(re.findall(r"^\s*BEGIN\s+\w+\s*;", text, re.M | re.I))
    ends = len(re.findall(r"^\s*END\s*;", text, re.M | re.I))
    if not begins:
        r.fail("blocks", "no BEGIN/END blocks")
    elif begins != ends:
        r.warn("blocks", f"{begins} BEGIN but {ends} END statements")
    else:
        r.ok("blocks", f"{begins} BEGIN/END blocks")


def _validate_clustal(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    head = lines[0].upper() if lines else ""
    if not lines or not any(head.startswith(k) for k in ("CLUSTAL", "MUSCLE", "PROBCONS", "PROMALS3D", "MAFFT", "T-COFFEE")):
        r.fail("header", "missing CLUSTAL-compatible alignment header")
        return
    seq_lines = [l for l in lines[1:] if l.strip() and not l.startswith(" ") and not l.strip().startswith("#")]
    if len(seq_lines) < 2:
        r.fail("sequences", "fewer than 2 alignment rows")
    else:
        r.ok("alignment", f"{len(seq_lines)} aligned rows")


def _validate_msf(data: bytes, r: Result) -> None:
    text = _text(data)
    if not (text.startswith("!!") or "MSF:" in text[:500]):
        r.fail("header", "missing GCG MSF header")
        return
    m = re.search(r"MSF:\s*(\d+)", text[:500])
    header_decl = int(m.group(1)) if m else None
    after = text.split("//", 1)[1] if "//" in text else text
    seq_lines = []
    for line in after.splitlines():
        if not line.strip() or line.startswith("!!"):
            continue
        m2 = re.match(r"^\s*(\S+)\s+([A-Za-z.\-* ]+?)\s*$", line)
        if m2 and not m2.group(1).endswith(":"):
            seq_lines.append(line)
    if not seq_lines:
        r.fail("sequences", "no aligned sequence lines after //")
        return
    lengths = []
    for line in seq_lines:
        m2 = re.match(r"^\s*\S+\s+(.+?)\s*$", line)
        if m2:
            lengths.append(len(m2.group(1).replace(" ", "")))
    max_block = max(lengths) if lengths else 0
    blocks = (max_block + 49) // 50
    total_cols = max_block * blocks if blocks else max_block
    # Each sequence appears across multiple blocks: approximate columns from line width * passes
    if header_decl is not None:
        if max_block == header_decl:
            r.ok("length", f"MSF: {header_decl} matches line width")
        else:
            # number of blocks per sequence = number of aligned rows / unique names
            names = []
            for l in seq_lines:
                mm = re.match(r"^\s*(\S+)\s+", l)
                if mm:
                    names.append(mm.group(1))
            unique = len(set(names))
            inferred = max_block * (len(names) // unique) if unique else max_block
            if inferred != header_decl:
                r.warn("length", f"header declares MSF: {header_decl}; sequence blocks span {inferred} columns")
            else:
                r.ok("length", f"header MSF: {header_decl} matches {inferred} alignment columns")
    r.ok("alignment", f"{len(seq_lines)} aligned sequence lines")


def _validate_phylip(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        r.fail("header", "empty file")
        return
    m = re.match(r"^\s*(\d+)\s+(\d+)\s*$", lines[0])
    if not m:
        r.fail("header", "first line is not 'ntaxa nchars'")
        return
    ntax, nchar = int(m.group(1)), int(m.group(2))
    rows = 0
    for l in lines[1:]:
        if re.match(r"^\s*" + str(ntax) + r"\s+" + str(nchar) + r"\s*$", l):
            continue
        rows += 1
    if rows < ntax:
        r.fail("taxa", f"header declares {ntax} taxa but only {rows} data lines found")
    else:
        r.ok("header", f"ntaxa={ntax}, nchars={nchar}; {rows} data/continuation lines")


def _validate_stockholm(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.lstrip().startswith("# STOCKHOLM"):
        r.fail("header", "missing '# STOCKHOLM' header")
        return
    if "//" not in text:
        r.fail("terminator", "missing '//' end-of-record marker")
        return
    r.ok("record", "Stockholm header and // terminator present")


# --- database flat files -----------------------------------------------------

def _validate_genbank(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.startswith("LOCUS"):
        r.fail("header", "missing LOCUS line")
        return
    if "ORIGIN" not in text:
        r.warn("origin", "no ORIGIN sequence block")
    if "//" not in text:
        r.fail("terminator", "missing // record terminator")
        return
    records = len(re.findall(r"^LOCUS\s", text, re.M))
    r.ok("records", f"{records} GenBank record(s) with // terminator")


def _validate_embl(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.startswith("ID   "):
        r.fail("header", "missing ID line")
        return
    if "//" not in text:
        r.fail("terminator", "missing // record terminator")
        return
    records = len(re.findall(r"^ID\s+", text, re.M))
    r.ok("records", f"{records} EMBL record(s) with // terminator")


def _validate_uniprot(data: bytes, r: Result) -> None:
    if data.lstrip().startswith(b"<"):
        _validate_xml(data, "uniprot", r)
        return
    text = _text(data)
    if not text.startswith("ID   "):
        r.fail("header", "missing ID line")
        return
    if "//" not in text:
        r.fail("terminator", "missing // terminator")
        return
    r.ok("record", "UniProtKB flat-file record with // terminator")


def _validate_cellosaurus(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.search(r"^ID\s+", text, re.M):
        r.fail("header", "missing ID line")
        return
    if not re.search(r"^AC\s+", text, re.M):
        r.fail("accession", "missing AC line")
        return
    r.ok("record", "Cellosaurus ID/AC lines present")


def _validate_kegg(data: bytes, r: Result) -> None:
    if data.lstrip().startswith(b"<"):
        _validate_xml(data, "kegg", r)
        return
    text = _text(data)
    if not re.match(r"^ENTRY\s+", text):
        r.fail("header", "missing ENTRY line")
        return
    r.ok("record", "KEGG flat-file ENTRY record")


def _validate_go(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not lines:
        r.fail("empty", "empty file")
        return
    if lines[0].startswith("!gaf"):
        rows = 0
        for i, line in enumerate(lines, 1):
            if line.startswith("!") or not line.strip():
                continue
            cols = line.split("\t")
            if len(cols) < 15:
                r.fail("columns", f"line {i}: {len(cols)} columns, GAF needs 17")
                return
            rows += 1
        r.ok("records", f"{rows} GAF rows")
    elif lines[0].startswith("!gpi"):
        rows = 0
        for i, line in enumerate(lines, 1):
            if line.startswith("!") or not line.strip():
                continue
            cols = line.split("\t")
            if len(cols) < 4:
                r.fail("columns", f"line {i}: {len(cols)} columns, GPI needs 5")
                return
            rows += 1
        r.ok("records", f"{rows} GPI rows")
    else:
        r.fail("header", "missing !gaf-version or !gpi-version header")


def _validate_obo(data: bytes, r: Result) -> None:
    text = _text(data)
    if "format-version:" not in text[:500]:
        r.fail("header", "missing format-version header")
        return
    if "[Term]" not in text and "[Typedef]" not in text:
        r.fail("content", "no [Term]/[Typedef] stanzas")
        return
    r.ok("content", f"{text.count('[Term]')} Term stanzas")


# --- chemistry / structure ---------------------------------------------------

def _validate_sdf(data: bytes, r: Result) -> None:
    text = _text(data)
    records = [x for x in text.split("$$$$") if x.strip()]
    if not records:
        r.fail("records", "no SDF records separated by $$$$")
        return
    for n, rec in enumerate(records, 1):
        if "M  END" not in rec:
            r.fail("record", f"record {n}: missing M  END")
            return
        lines = rec.lstrip("\n").splitlines()
        if len(lines) < 4:
            r.fail("record", f"record {n}: too few lines")
            return
        counts = lines[3]
        if "V2000" in counts or "V3000" in counts:
            continue
        try:
            int(counts.split()[0]); int(counts.split()[1])
        except Exception:
            r.fail("counts", f"record {n}: cannot parse atom/bond counts line")
            return
    r.ok("records", f"{len(records)} SDF records with M  END")


def _validate_mol2(data: bytes, r: Result) -> None:
    text = _text(data)
    if "@<TRIPOS>MOLECULE" not in text:
        r.fail("header", "missing @<TRIPOS>MOLECULE")
        return
    if "@<TRIPOS>ATOM" not in text:
        r.fail("atoms", "missing @<TRIPOS>ATOM section")
        return
    r.ok("sections", "MOLECULE and ATOM sections present")


def _validate_pdb(data: bytes, r: Result, pqr: bool = False) -> None:
    text = _text(data)
    lines = text.splitlines()
    atom_lines = [l for l in lines if l.startswith(("ATOM", "HETATM"))]
    if not atom_lines:
        r.warn("atoms", "no ATOM/HETATM records")
    if pqr:
        bad = 0
        for l in atom_lines[:20]:
            cols = l.split()
            if len(cols) < 9:
                bad += 1
        if bad:
            r.fail("columns", "PQR atom lines lack charge/radius fields")
        else:
            r.ok("atoms", f"{len(atom_lines)} atom lines with charge/radius columns")
    else:
        r.ok("atoms", f"{len(atom_lines)} ATOM/HETATM records")
    if atom_lines and not all(len(l) >= 54 for l in atom_lines[:20]):
        r.warn("columns", "some PDB atom lines are shorter than 54 columns")


def _validate_mmcif(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.match(r"^data_", text.lstrip()):
        r.fail("header", "missing data_ block header")
        return
    if "_atom_site." not in text:
        r.fail("loop", "missing _atom_site. categories")
        return
    r.ok("content", "_atom_site category present")


def _validate_pfm(data: bytes, r: Result) -> None:
    rows = []
    for i, line in enumerate(_nonempty_lines(_text(data)), 1):
        vals = line.split()
        try:
            [float(v) for v in vals]
        except ValueError:
            r.fail("row", f"line {i}: non-numeric matrix value")
            return
        rows.append(len(vals))
    if len(rows) != 4:
        r.fail("rows", f"{len(rows)} matrix rows, PFM has 4 (A/C/G/T)")
    elif len(set(rows)) != 1:
        r.fail("columns", f"matrix rows have differing widths: {rows}")
    else:
        r.ok("matrix", f"4 x {rows[0]} numeric matrix")


def _validate_transfac(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.search(r"^AC\s+\S+", text, re.M):
        r.fail("header", "missing AC line")
        return
    if not re.search(r"^ID\s+\S+", text, re.M):
        r.fail("header", "missing ID line")
        return
    r.ok("record", "TRANSFAC AC/XX/ID record present")


def _validate_prosite(data: bytes, r: Result) -> None:
    text = _text(data)
    if text.lstrip().startswith("{PDOC"):
        if not re.search(r"^\{PS\d+;", text, re.M):
            r.warn("references", "PDOC record without PS cross-references")
        r.ok("record", "PROSITE documentation record")
        return
    if not text.startswith("ID   "):
        r.fail("header", "missing ID line")
        return
    if not re.search(r"^AC\s+PS\d+;", text, re.M):
        r.fail("accession", "missing AC PS accession line")
        return
    r.ok("record", "PROSITE entry ID/AC lines present")


def _validate_primer3(data: bytes, r: Result) -> None:
    text = _text(data)
    if "EPRIMER3 RESULTS" in text or "PRIMER3 RESULTS" in text:
        if "FORWARD PRIMER" not in text and "PRIMER" not in text.upper():
            r.warn("results", "no primer result blocks found")
        r.ok("record", "EMBOSS eprimer3 results report")
        return
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines or "=" not in lines[0]:
        r.fail("header", "expected Primer3 key=value lines")
        return
    bad = [l for l in lines if "=" not in l and not l.startswith("#")]
    if bad:
        r.fail("lines", f"line without '=': {bad[0][:40]}")
    else:
        r.ok("parameters", f"{len(lines)} key=value parameter lines")


# --- misc text / profiles ----------------------------------------------------

def _validate_emboss(data: bytes, r: Result) -> None:
    text = _text(data)
    if "# Program:" not in text[:1000]:
        r.fail("header", "missing '# Program:' line")
        return
    if "########################################" not in text[:500]:
        r.warn("banner", "missing EMBOSS banner")
    r.ok("record", "EMBOSS report header present")


def _validate_compass(data: bytes, r: Result) -> None:
    text = _text(data)
    if "Threshold of effective gap content" not in text[:1000] and "Ali1:" not in text[:300]:
        r.fail("header", "missing COMPASS profile fields")
        return
    r.ok("record", "COMPASS profile record")


def _validate_intelligenetics(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.startswith(";"):
        r.fail("header", "missing ';' comment/header lines")
        return
    if "; LOCUS" not in text[:5000]:
        r.warn("locus", "no ; LOCUS line")
    r.ok("record", "IntelliGenetics comments present")


def _validate_genepop(data: bytes, r: Result) -> None:
    lines = _nonempty_lines(_text(data))
    if not lines:
        r.fail("empty", "empty GENEPOP file")
        return
    r.ok("records", f"{len(lines)} lines; first line: {lines[0][:50]}")


def _validate_ace(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.search(r"^AS\s+\d+\s+\d+", text[:500], re.M):
        r.fail("header", "missing AS assembly header")
        return
    if not re.search(r"^CO\s+", text, re.M):
        r.fail("contig", "missing CO contig line")
        return
    r.ok("record", "ACE AS/CO records present")


def _validate_phd(data: bytes, r: Result) -> None:
    text = _text(data)
    begins = len(re.findall(r"^BEGIN_SEQUENCE\b", text, re.M))
    ends = len(re.findall(r"^END_SEQUENCE\b", text, re.M))
    if not begins:
        r.fail("header", "no BEGIN_SEQUENCE records")
    elif begins != ends:
        r.fail("records", f"{begins} BEGIN_SEQUENCE but {ends} END_SEQUENCE")
    else:
        r.ok("records", f"{begins} PHD records")


def _validate_mgf(data: bytes, r: Result) -> None:
    text = _text(data)
    begins = len(re.findall(r"^BEGIN IONS\s*$", text, re.M))
    ends = len(re.findall(r"^END IONS\s*$", text, re.M))
    if not begins:
        r.fail("header", "no BEGIN IONS blocks")
    elif begins != ends:
        r.fail("blocks", f"{begins} BEGIN IONS but {ends} END IONS")
    else:
        r.ok("blocks", f"{begins} MGF ion blocks")


def _validate_msp(data: bytes, r: Result) -> None:
    text = _text(data)
    names = len(re.findall(r"^Name:", text, re.M))
    peaks = len(re.findall(r"^Num Peaks:", text, re.M | re.I))
    if not names:
        r.fail("header", "no Name: fields")
        return
    if names != peaks:
        r.warn("records", f"{names} Name fields but {peaks} Num Peaks fields")
    r.ok("records", f"{names} MSP records")


def _validate_hmmer(data: bytes, r: Result) -> None:
    text = _text(data)
    if not any(k in text[:2000] for k in ("HMMER", "hmmsearch", "hmmscan", "# target name", "full sequence")):
        r.fail("header", "no HMMER header or result columns")
        return
    r.ok("record", "HMMER report")


def _validate_infernal(data: bytes, r: Result) -> None:
    text = _text(data)
    if not any(k in text[:2000] for k in ("INFERNAL", "cmsearch", "cmscan", "#target name")):
        r.fail("header", "no Infernal header")
        return
    r.ok("record", "Infernal report")


def _validate_hhsuite(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.startswith("Query") or "Match_columns" not in text[:500]:
        r.fail("header", "missing HHR Query/Match_columns fields")
        return
    r.ok("record", "HH-suite HHR report")


def _validate_as(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.match(r"^table\s+\w+", text):
        r.fail("header", "missing 'table name' declaration")
        return
    if not re.search(r"^\s*(?:string|uint|int|lstring|float|char|uword|word)\s+\w+;", text, re.M):
        r.fail("columns", "no typed autoSQL field declarations")
        return
    r.ok("schema", "autoSQL table and typed fields present")


def _validate_gct(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = text.splitlines()
    if not lines or not lines[0].startswith(("#1.2", "#1.3")):
        r.fail("header", "missing GCT version line")
        return
    if len(lines) < 3:
        r.fail("lines", "too few lines")
        return
    dims = lines[1].split("\t")
    try:
        rows, cols = int(dims[0]), int(dims[1])
    except Exception:
        r.fail("dimensions", f"cannot parse dimensions line: {lines[1][:40]!r}")
        return
    data_rows = [l for l in lines[3:] if l.strip()]
    if len(data_rows) != rows:
        r.warn("rows", f"header says {rows} rows but file has {len(data_rows)} data rows")
    header_cols = len(lines[2].split("\t"))
    if header_cols - 2 != cols:
        r.warn("columns", f"header says {cols} columns but header line has {header_cols - 2}")
    r.ok("dimensions", f"declared {rows} x {cols}, found {len(data_rows)} rows / {header_cols - 2} columns")


def _validate_gwas(data: bytes, r: Result) -> None:
    lines = _nonempty_lines(_text(data))
    if not lines:
        r.fail("empty", "empty GWAS file")
        return
    rows = 0
    for i, line in enumerate(lines, 1):
        cols = line.split()
        if i == 1 and not cols[0].replace("rs", "").isdigit() and not cols[1].isdigit():
            continue
        if len(cols) < 4:
            r.fail("row", f"line {i}: fewer than 4 fields")
            return
        try:
            float(cols[3])
        except ValueError:
            r.fail("pvalue", f"line {i}: P value is not numeric")
            return
        rows += 1
    r.ok("records", f"{rows} GWAS data rows")


def _validate_seg(data: bytes, r: Result) -> None:
    lines = [l for l in _text(data).splitlines() if l.strip()]
    if not lines:
        r.fail("empty", "empty SEG file")
        return
    rows = 0
    for i, line in enumerate(lines, 1):
        if line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) < 6:
            r.fail("row", f"line {i}: {len(cols)} fields, SEG needs 6")
            return
        if cols[0] == "SampleID" or not cols[2].lstrip("-").isdigit():
            if cols[0] in ("SampleID", "sample", "ID"):
                continue
        try:
            int(cols[2]); int(cols[3]); float(cols[5])
        except ValueError:
            r.fail("row", f"line {i}: start/end/value not numeric")
            return
        rows += 1
    if not rows:
        r.fail("records", "no SEG data rows")
    else:
        r.ok("records", f"{rows} SEG rows")


def _validate_csv(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        r.fail("empty", "empty table")
        return
    delim = "\t" if "\t" in lines[0] else ","
    rows = list(csv.reader(lines, delimiter=delim))
    if not rows:
        r.fail("records", "no rows")
        return
    width = len(rows[0])
    if width < 2:
        r.fail("columns", f"only {width} column with delimiter {delim!r}")
        return
    for n, row in enumerate(rows[1:], 2):
        if len(row) != width:
            r.fail("row", f"line {n}: {len(row)} fields, header has {width}")
            return
    r.ok("records", f"{len(rows)} rows x {width} columns, delimiter {'TAB' if delim == chr(9) else 'COMMA'}")


def _validate_txt(data: bytes, r: Result) -> None:
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        try:
            data.decode("latin-1")
        except Exception as exc:
            r.fail("text", str(exc))
            return
    r.ok("text", "decodes as text")


def _validate_cel(data: bytes, r: Result) -> None:
    text = _text(data)
    lines = _nonempty_lines(text)
    if not lines:
        r.fail("empty", "empty CEL file")
        return
    first = lines[0].replace("\t", " ").strip()
    if first.startswith("x y lux avg type"):
        rows = 0
        for i, line in enumerate(lines[1:], 2):
            cols = line.split()
            if len(cols) != 5:
                r.fail("row", f"line {i}: {len(cols)} fields, expected 5 (x y lux avg type)")
                return
            try:
                int(cols[0]); int(cols[1]); float(cols[2]); float(cols[3]); int(cols[4])
            except ValueError:
                r.fail("row", f"line {i}: non-numeric CEL grid value")
                return
            rows += 1
        r.ok("grid", f"text CEL grid with {rows} rows")
    elif "[CEL]" in text[:500] or "Affymetrix" in text[:500]:
        r.ok("record", "Affymetrix CEL text record header present")
    else:
        r.fail("header", "unrecognised CEL layout")


def _validate_soft(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.search(r"^\^[A-Z]+", text, re.M):
        r.fail("header", "no ^ENTITY records")
        return
    entities = len(re.findall(r"^\^[A-Z]+", text, re.M))
    r.ok("records", f"{entities} SOFT entity blocks")


def _validate_fssp(data: bytes, r: Result) -> None:
    text = _text(data)
    if not text.startswith("FSSP"):
        r.fail("header", "missing FSSP header")
        return
    r.ok("record", "FSSP header present")


def _validate_paml(data: bytes, r: Result) -> None:
    text = _text(data)
    if not re.search(r"^\s*(?:seqfile|treefile|outfile)\s*=", text, re.M):
        r.fail("parameters", "no PAML key = value control lines")
        return
    r.ok("parameters", "PAML control keys present")


def _validate_blast(data: bytes, r: Result) -> None:
    if data.lstrip().startswith(b"<"):
        if re.search(rb"<html", data[:500], re.I):
            _validate_blast_html(data, r)
        else:
            _validate_xml(data, "blast", r)
        return
    r.fail("content", "not XML/HTML BLAST output")


def _validate_blast_html(data: bytes, r: Result) -> None:
    text = _text(data)
    if "<HTML" not in text[:500].upper() or "BLAST" not in text[:2000].upper():
        r.fail("header", "not a BLAST HTML report")
        return
    if "<PRE>" in text[:3000].upper():
        r.ok("report", "BLAST HTML report with <PRE> alignment block")
    else:
        r.warn("report", "HTML page without <PRE> alignment block")


def _validate_blastdb(data: bytes, slug: str, filename: Optional[str], r: Result) -> None:
    name = (filename or "").lower()
    if name.endswith((".nhr", ".nin", ".nsq", ".phr", ".pin", ".psq")):
        if not data:
            r.fail("file", "empty BLAST index file")
        else:
            r.ok("index", f"BLAST database index file {Path(name).suffix} ({len(data)} bytes)")
        return
    if data.lstrip().startswith(b">"):
        _validate_fasta(data, r)
        return
    # heuristic: binary index header starts with 0x0a or has 4-byte count followed by volume
    if len(data) >= 4:
        r.warn("index", "unrecognised BLAST database file content")
    else:
        r.fail("file", "too small")


def _validate_sff(data: bytes, r: Result) -> None:
    if not data.startswith(b".sff"):
        r.fail("magic", "missing .sff magic")
        return
    if len(data) < 31:
        r.fail("header", "truncated SFF header")
        return
    version = data[4:8].decode("latin-1")
    r.ok("magic", f"SFF version {version}, {len(data)} bytes")


def _validate_tdf(data: bytes, r: Result) -> None:
    if not data.startswith(b"TDF4"):
        r.fail("magic", "missing TDF4 magic")
        return
    if len(data) < 24:
        r.fail("header", "truncated TDF header")
        return
    version = struct.unpack("<I", data[4:8])[0]
    r.ok("magic", f"TDF version {version}, header {len(data)} bytes")


def _validate_twobit(data: bytes, r: Result) -> None:
    if data[:4] not in (b"C'\x41\x1a", b"\x1aA'C"):
        r.fail("magic", "missing 2bit magic 0x1A412743")
        return
    if len(data) < 16:
        r.fail("header", "truncated 2bit header")
        return
    r.ok("magic", "2bit magic and 16-byte header present")


def _validate_nib(data: bytes, r: Result) -> None:
    if data[:4] not in (b"k\xe9=:", b":=\xe9k"):
        r.fail("magic", "missing nib magic 0x6BE93D3A")
        return
    if len(data) < 8:
        r.fail("header", "truncated nib header")
        return
    r.ok("magic", f"nib magic present ({len(data)} bytes)")


def _validate_bigwig_bigbed(data: bytes, slug: str, r: Result) -> None:
    expected = (b"&\xfc\x8f\x88", b"\x88\x8f\xfc&") if slug == "bigwig" else (b"\xeb\xf2\x89\x87", b"\x87\x89\xf2\xeb")
    if data[:4] not in expected:
        r.fail("magic", f"missing {slug} magic")
        return
    if len(data) < 64:
        r.fail("header", "truncated 64-byte header")
        return
    version = struct.unpack("<H", data[4:6])[0]
    r.ok("header", f"{slug} version {version}, 64-byte header")
    if data[-4:] != data[:4]:
        r.warn("eof", "magic not duplicated at end of file")


def _validate_abif(data: bytes, r: Result) -> None:
    if not data.startswith(b"ABIF"):
        r.fail("magic", "missing ABIF magic")
        return
    r.ok("magic", "ABIF magic present")


def _validate_xdna(data: bytes, r: Result) -> None:
    if len(data) < 112 or data[:2] != b"\x00\x01":
        r.fail("header", "not a 112-byte xDNA v1 header")
        return
    r.ok("header", "112-byte xDNA header")


def _validate_snapgene(data: bytes, r: Result) -> None:
    if b"SnapGene" not in data[:32]:
        r.fail("header", "missing SnapGene packet marker")
        return
    r.ok("header", f"SnapGene packet header present ({len(data)} bytes)")


def _validate_gck(data: bytes, r: Result) -> None:
    if len(data) < 64:
        r.fail("file", "too short for a GCK file")
    else:
        r.ok("file", f"GCK binary container ({len(data)} bytes)")


def _validate_gfa2(data: bytes, r: Result) -> None:
    _validate_gfa(data, r)


VALIDATORS: Dict[str, Callable[[bytes, Result, Optional[str]], None]] = {}


def _reg(slug: str):
    def deco(fn):
        VALIDATORS[slug] = fn
        return fn
    return deco


# Register simple text/XML validators
def _make_xml(slug: str):
    def v(data: bytes, r: Result, filename: Optional[str]) -> None:
        _validate_xml(data, slug, r)
    return v


for _s in ("mzml", "mzxml", "mzidentml", "pepxml", "protxml", "phyloxml", "nexml",
           "seqxml", "sbml", "biopax", "interproscan", "entrez", "uniprot"):
    VALIDATORS[_s] = _make_xml(_s)

VALIDATORS.update({
    "png": lambda d, r, f: _validate_png(d, r),
    "sqlite": lambda d, r, f: _validate_sqlite(d, r),
    "xlsx": lambda d, r, f: _validate_xlsx(d, r),
    "bgzf": lambda d, r, f: _validate_bgzf(d, r),
    "fastq": lambda d, r, f: _validate_fastq(d, r),
    "fasta": lambda d, r, f: _validate_fasta(d, r),
    "qual": lambda d, r, f: _validate_qual(d, r),
    "a2m": lambda d, r, f: _validate_a2m(d, r),
    "pir": lambda d, r, f: _validate_pir(d, r),
    "saf": lambda d, r, f: _validate_saf(d, r),
    "sam": lambda d, r, f: _validate_sam(d, r),
    "bam": lambda d, r, f: _validate_bam(d, r),
    "cram": lambda d, r, f: _validate_cram(d, r),
    "bcf": lambda d, r, f: _validate_bcf(d, r),
    "vcf": lambda d, r, f: _validate_vcf(d, r),
    "gff": lambda d, r, f: _validate_gff(d, r, gtf=False),
    "gtf": lambda d, r, f: _validate_gff(d, r, gtf=True),
    "bed": lambda d, r, f: _validate_bed(d, r),
    "bedgraph": lambda d, r, f: _validate_bedgraph(d, r),
    "bedpe": lambda d, r, f: _validate_bedpe(d, r),
    "peaks": lambda d, r, f: _validate_peaks(d, r),
    "wig": lambda d, r, f: _validate_wig(d, r),
    "gfa": lambda d, r, f: _validate_gfa(d, r),
    "paf": lambda d, r, f: _validate_paf(d, r),
    "maf": lambda d, r, f: _validate_maf(d, r),
    "chain": lambda d, r, f: _validate_chain(d, r),
    "net": lambda d, r, f: _validate_net(d, r),
    "psl": lambda d, r, f: _validate_psl(d, r),
    "axt": lambda d, r, f: _validate_axt(d, r),
    "newick": lambda d, r, f: _validate_newick(d, r),
    "tree": lambda d, r, f: _validate_newick(d, r),
    "nexus": lambda d, r, f: _validate_nexus(d, r),
    "clustal": lambda d, r, f: _validate_clustal(d, r),
    "msf": lambda d, r, f: _validate_msf(d, r),
    "phylip": lambda d, r, f: _validate_phylip(d, r),
    "stockholm": lambda d, r, f: _validate_stockholm(d, r),
    "genbank": lambda d, r, f: _validate_genbank(d, r),
    "embl": lambda d, r, f: _validate_embl(d, r),
    "cellosaurus": lambda d, r, f: _validate_cellosaurus(d, r),
    "uniprot": lambda d, r, f: _validate_uniprot(d, r),
    "kegg": lambda d, r, f: _validate_kegg(d, r),
    "go": lambda d, r, f: _validate_go(d, r),
    "obo": lambda d, r, f: _validate_obo(d, r),
    "sdf": lambda d, r, f: _validate_sdf(d, r),
    "mol2": lambda d, r, f: _validate_mol2(d, r),
    "pdb": lambda d, r, f: _validate_pdb(d, r, pqr=False),
    "pqr": lambda d, r, f: _validate_pdb(d, r, pqr=True),
    "mmcif": lambda d, r, f: _validate_mmcif(d, r),
    "pfm": lambda d, r, f: _validate_pfm(d, r),
    "transfac": lambda d, r, f: _validate_transfac(d, r),
    "prosite": lambda d, r, f: _validate_prosite(d, r),
    "primer3": lambda d, r, f: _validate_primer3(d, r),
    "emboss": lambda d, r, f: _validate_emboss(d, r),
    "compass": lambda d, r, f: _validate_compass(d, r),
    "intelligenetics": lambda d, r, f: _validate_intelligenetics(d, r),
    "genepop": lambda d, r, f: _validate_genepop(d, r),
    "ace": lambda d, r, f: _validate_ace(d, r),
    "phd": lambda d, r, f: _validate_phd(d, r),
    "mgf": lambda d, r, f: _validate_mgf(d, r),
    "msp": lambda d, r, f: _validate_msp(d, r),
    "hmmer": lambda d, r, f: _validate_hmmer(d, r),
    "infernal": lambda d, r, f: _validate_infernal(d, r),
    "hhsuite": lambda d, r, f: _validate_hhsuite(d, r),
    "as": lambda d, r, f: _validate_as(d, r),
    "gct": lambda d, r, f: _validate_gct(d, r),
    "gwas": lambda d, r, f: _validate_gwas(d, r),
    "seg": lambda d, r, f: _validate_seg(d, r),
    "csv": lambda d, r, f: _validate_csv(d, r),
    "txt": lambda d, r, f: _validate_txt(d, r),
    "cel": lambda d, r, f: _validate_cel(d, r),
    "soft": lambda d, r, f: _validate_soft(d, r),
    "fssp": lambda d, r, f: _validate_fssp(d, r),
    "paml": lambda d, r, f: _validate_paml(d, r),
    "blast": lambda d, r, f: _validate_blast(d, r),
    "blastdb": lambda d, r, f: _validate_blastdb(d, "blastdb", f, r),
    "sff": lambda d, r, f: _validate_sff(d, r),
    "tdf": lambda d, r, f: _validate_tdf(d, r),
    "twobit": lambda d, r, f: _validate_twobit(d, r),
    "nib": lambda d, r, f: _validate_nib(d, r),
    "bigwig": lambda d, r, f: _validate_bigwig_bigbed(d, "bigwig", r),
    "bigbed": lambda d, r, f: _validate_bigwig_bigbed(d, "bigbed", r),
    "abi": lambda d, r, f: _validate_abif(d, r),
    "xdna": lambda d, r, f: _validate_xdna(d, r),
    "snapgene": lambda d, r, f: _validate_snapgene(d, r),
    "gck": lambda d, r, f: _validate_gck(d, r),
    "mztab": lambda d, r, f: _validate_mztab(d, r),
    "cdao": lambda d, r, f: _validate_cdao(d, r),
    "mz5": lambda d, r, f: _validate_hdf5(d, r, "mz5"),
    "mzmlb": lambda d, r, f: _validate_hdf5(d, r, "mzmlb"),
    "anndata": lambda d, r, f: _validate_anndata(d, r),
    "smi": lambda d, r, f: _validate_smi(d, r),
    "matrix10x": lambda d, r, f: _validate_matrix10x(d, r, f),
    "mauve": lambda d, r, f: _validate_mauve(d, r),
    "biosql": lambda d, r, f: _validate_biosql(d, r),
    "ace": lambda d, r, f: _validate_ace(d, r),
})


def _validate_anndata(data: bytes, r: Result) -> None:
    if data.startswith(b"\x89HDF"):
        _validate_hdf5(data, r, "anndata")
        return
    if data[:4] == b"PK\x03\x04":
        zf = _validate_zip(data, r)
        if not zf:
            return
        names = zf.namelist()
        if not any(n.endswith(".zgroup") or n == ".zgroup" for n in names):
            r.fail("zarr", "ZIP archive lacks Zarr .zgroup metadata")
        else:
            r.ok("zarr", f"Zarr ZIP archive with {len(names)} entries")
        return
    r.fail("signature", "neither HDF5 nor ZIP/Zarr")


def _validate_matrix10x(data: bytes, r: Result, filename: Optional[str]) -> None:
    text = _text(data)
    lines = text.splitlines()
    nonempty = _nonempty_lines(text)
    if not nonempty:
        r.fail("empty", "empty 10x file")
        return
    if nonempty[0].startswith("%%MatrixMarket"):
        r.ok("header", nonempty[0])
        if len(nonempty) < 3:
            r.fail("dimensions", "missing dimension line")
            return
        dims = nonempty[2].split()
        if len(dims) != 3:
            r.fail("dimensions", "dimension line must be 'rows cols nnz'")
            return
        try:
            rows, cols, nnz = map(int, dims)
        except ValueError:
            r.fail("dimensions", "non-integer dimensions")
            return
        entries = len(nonempty) - 3
        if entries != nnz:
            r.warn("entries", f"header declares {nnz} entries, found {entries}")
        else:
            r.ok("matrix", f"{rows} x {cols}, {nnz} entries")
    else:
        # genes.tsv / barcodes.tsv: one ID per line, tab-separated optional extra column
        cols = {len(l.split("\t")) for l in nonempty[:100]}
        r.ok("records", f"{len(nonempty)} lines; {sorted(cols)} tab columns")


def _validate_mauve(data: bytes, r: Result) -> None:
    text = _text(data)
    if text.startswith("#FormatVersion Mauve"):
        if ">" in text or "=" in text:
            r.ok("header", "Mauve XMFA header")
        else:
            r.fail("content", "XMFA header without sequence blocks")
        return
    if "_leftend" in text.splitlines()[0] if text.splitlines() else False:
        r.ok("header", "Mauve backbone header")
        return
    r.fail("header", "missing Mauve XMFA/backbone header")


def _validate_biosql(data: bytes, r: Result) -> None:
    text = _text(data)
    tables = re.findall(r"CREATE\s+TABLE\s+(?:IF NOT EXISTS\s+)?`?(\w+)`?", text, re.I)
    if not tables:
        r.fail("schema", "no CREATE TABLE statements")
        return
    r.ok("schema", f"{len(tables)} CREATE TABLE statements ({', '.join(tables[:5])})")
    if "bioentry" not in tables:
        r.warn("tables", "no bioentry table in schema")


def _validate_smi(data: bytes, r: Result) -> None:
    lines = [l for l in _text(data).splitlines() if l.strip()]
    if not lines:
        r.fail("records", "no SMILES lines")
    else:
        r.ok("records", f"{len(lines)} lines (SMILES with optional names)")


def validate_bytes(data: bytes, format_slug: Optional[str] = None,
                   filename: Optional[str] = None) -> Dict[str, Any]:
    """Validate raw bytes against a format's structural rules.

    Returns valid=None and supported=False when no validator exists for the format.
    If format_slug is None, the top detection candidate is used and reported.
    """
    slug = format_slug
    detected = None
    if not slug or slug == "auto":
        from .detect import detect_bytes
        det = detect_bytes(data, filename=filename)
        cands = det.get("candidates", [])
        if not cands:
            return {"format": None, "supported": False, "valid": None,
                    "errors": ["could not detect format"], "warnings": [], "checks": []}
        detected = cands[0]["slug"]
        slug = detected
    slug = slug.lower().strip()
    if slug not in VALIDATORS:
        return {
            "format": slug,
            "supported": False,
            "valid": None,
            "errors": [],
            "warnings": [f"no structural validator available for {slug!r}; "
                         f"compare the file with a sample via list_samples/read_sample"],
            "checks": [],
            **({"detected": detected} if detected else {}),
        }
    r = Result(slug)
    payload = data
    # Transparently decompress gzip/bzip2 data for formats whose validators expect text/bytes.
    if slug not in ("bgzf", "bam", "bcf", "anndata", "xlsx"):
        if data[:2] == b"\x1f\x8b":
            inner = _validate_gzip_integrity(data, r)
            if inner is not None:
                payload = inner
        elif data[:3] == b"BZh":
            try:
                payload = bz2.decompress(data)
                r.ok("bzip2", f"bzip2 stream decompresses to {len(payload)} bytes")
            except Exception as exc:
                r.fail("bzip2", str(exc))
                return r.as_dict()
    try:
        VALIDATORS[slug](payload, r, filename)
    except Exception as exc:
        r.fail("validator", f"unexpected error: {exc}")
    out = r.as_dict()
    if detected:
        out["detected"] = detected
    return out


def validate_path(path: Path | str, format_slug: Optional[str] = None) -> Dict[str, Any]:
    p = Path(path)
    data = p.read_bytes()
    return validate_bytes(data, format_slug=format_slug, filename=p.name)
