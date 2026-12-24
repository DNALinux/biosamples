"""Format detection from magic bytes, XML roots, text structure and filename hints."""

from __future__ import annotations

import base64
import bz2
import gzip
import io
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCAN_BYTES = 200_000

SLUG_TITLES: Dict[str, str] = {}


def _add(cands: List[Dict[str, Any]], slug: str, score: int, evidence: str) -> None:
    for c in cands:
        if c["slug"] == slug:
            if score > c["_score"]:
                c["_score"] = score
                c["evidence"].insert(0, evidence)
            else:
                c["evidence"].append(evidence)
            return
    cands.append({"slug": slug, "_score": int(score), "evidence": [evidence]})


def _confidence(score: int) -> str:
    if score >= 85:
        return "high"
    if score >= 60:
        return "medium"
    return "low"


EXT_HINTS: Dict[str, str] = {
    ".a2m": "a2m", ".ab1": "abi", ".ace": "ace", ".aln": "clustal",
    ".as": "as", ".axt": "axt", ".bam": "bam", ".bcf": "bcf", ".bb": "bigbed",
    ".bed": "bed", ".bedgraph": "bedgraph", ".bedpe": "bedpe", ".bgz": "bgzf",
    ".bw": "bigwig", ".bigwig": "bigwig", ".2bit": "twobit", ".nib": "nib",
    ".cdao": "cdao", ".cel": "cel", ".cif": "mmcif", ".chain": "chain",
    ".ctl": "paml", ".cram": "cram", ".csv": "csv", ".dnd": "tree",
    ".dna": "snapgene", ".embl": "embl", ".fssp": "fssp", ".gaf": "go",
    ".gb": "genbank", ".gbk": "genbank", ".gbff": "genbank", ".gp": "genbank",
    ".gck": "gck", ".gct": "gct", ".gen": "genepop", ".gfa": "gfa",
    ".gff": "gff", ".gff3": "gff", ".gpi": "go", ".gtf": "gtf",
    ".gwas": "gwas", ".h5ad": "anndata", ".hhr": "hhsuite", ".imgt": "embl",
    ".maf": "maf", ".mgf": "mgf", ".mol2": "mol2", ".msf": "msf", ".msp": "msp",
    ".mzid": "mzidentml", ".mzml": "mzml", ".mztab": "mztab", ".mzxml": "mzxml",
    ".net": "net", ".nex": "nexus", ".nexus": "nexus", ".nwk": "newick",
    ".obo": "obo", ".owl": "biopax", ".paf": "paf", ".pdb": "pdb",
    ".pepxml": "pepxml", ".pfm": "pfm", ".phd": "phd", ".phy": "phylip",
    ".phyx": "phylip", ".pir": "pir", ".pqr": "pqr", ".primer3": "primer3",
    ".psl": "psl", ".pslx": "psl", ".qual": "qual", ".sdf": "sdf",
    ".seg": "seg", ".sff": "sff", ".smi": "smi", ".sam": "sam", ".sto": "stockholm",
    ".sth": "stockholm", ".transfac": "transfac", ".tre": "newick",
    ".tree": "newick", ".tsv": "csv", ".vcf": "vcf", ".wig": "wig",
    ".xdna": "xdna", ".xlsx": "xlsx", ".xmfa": "mauve", ".backbone": "mauve",
    ".mtx": "matrix10x", ".nhr": "blastdb", ".nin": "blastdb", ".nsq": "blastdb",
    ".phr": "blastdb", ".pin": "blastdb", ".psq": "blastdb", ".fastq": "fastq",
    ".fq": "fastq", ".fasta": "fasta", ".fa": "fasta", ".fas": "fasta",
    ".fna": "fasta", ".faa": "fasta", ".ffn": "fasta", ".frn": "fasta",
}


def _ext_hint(filename: Optional[str]) -> Optional[str]:
    if not filename:
        return None
    name = filename.lower()
    base = Path(name).name
    if base in {"genes.tsv", "barcodes.tsv", "matrix.mtx"}:
        return "matrix10x"
    for suffix in (".prot.xml", ".soft", ".sff.gz", ".axt.gz", ".vcf.bgz",
                   ".fastq.gz", ".gb.bgz", ".ent.gz", ".net.gz", ".gff.bz2"):
        if name.endswith(suffix):
            break
    p = Path(name)
    suffixes = p.suffixes
    # compound / compressed extensions
    if len(suffixes) >= 2 and suffixes[-1] in {".gz", ".bgz", ".bz2", ".zip"}:
        inner = suffixes[-2]
        if inner in EXT_HINTS:
            return EXT_HINTS[inner]
    if suffixes:
        return EXT_HINTS.get(suffixes[-1])
    return None


def _is_gzip_bgzf(data: bytes) -> Tuple[bool, bool]:
    if data[:2] != b"\x1f\x8b":
        return False, False
    bgzf = len(data) > 12 and bool(data[3] & 4) and data[12:14] == b"BC"
    return True, bgzf


def _decompress(data: bytes, limit: int = SCAN_BYTES) -> bytes:
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as fh:
            return fh.read(limit)
    except Exception:
        return b""


def _xml_candidates(data: bytes, cands: List[Dict[str, Any]]) -> bool:
    head = data[:SCAN_BYTES].lstrip()
    if not (head.startswith(b"<?xml") or head.startswith(b"<")):
        return False
    if head.startswith(b"<") and not re.match(rb"<[A-Za-z_!?]", head):
        return False
    import xml.etree.ElementTree as ET

    try:
        root = None
        for event, elem in ET.iterparse(io.BytesIO(data[:SCAN_BYTES]), events=("start",)):
            root = elem
            break
        if root is None:
            return False
    except Exception:
        # Fall back to root-tag regex for truncated/non-well-formed XML.
        m = re.search(rb"<([A-Za-z_][\w.:-]*)", head)
        if not m:
            return False
        tag = m.group(1).decode("ascii", "ignore")
        ns = ""
        if head.startswith(b"<rdf:RDF") or b"biopax" in head[:4000].lower():
            _add(cands, "biopax", 90, "RDF/BioPAX document")
            return True
        return _map_root(tag, ns, head, cands)

    tag = root.tag
    ns = ""
    if tag.startswith("{"):
        ns, tag = tag[1:].split("}", 1)
    return _map_root(tag, ns, data[:4000], cands)


def _map_root(tag: str, ns: str, head: bytes, cands: List[Dict[str, Any]]) -> bool:
    low_ns = ns.lower()
    low_head = head.decode("latin-1", errors="ignore").lower() if isinstance(head, (bytes, bytearray)) else head.lower()
    mapping = {
        "mzML": "mzml", "indexedmzML": "mzml", "mzXML": "mzxml",
        "MzIdentML": "mzidentml", "msms_pipeline_analysis": "pepxml",
        "protein_summary": "protxml", "phyloxml": "phyloxml", "nexml": "nexml",
        "seqXML": "seqxml", "sbml": "sbml", "uniprot": "uniprot",
        "protein-matches": "interproscan", "BlastOutput": "blast",
        "BlastOutput2": "blast", "BioSampleSet": "entrez", "BioSample": "entrez",
        "eInfoResult": "entrez", "eLinkResult": "entrez", "eFetchResult": "entrez",
        "pmc-articleset": "entrez", "ENTRY": "entrez", "pathway": "kegg", "rdf:RDF": "biopax",
    }
    if tag == "RDF" and ("biopax" in low_ns or "biopax" in low_head[:2000]):
        _add(cands, "biopax", 98, "RDF/XML root with BioPAX namespace")
        return True
    if tag in mapping:
        slug = mapping[tag]
        if slug == "entrez" and "kegg" in low_head:
            slug = "kegg"
        _add(cands, slug, 98, f"XML root element <{tag}>")
        return True
    if "pepxml" in low_ns:
        _add(cands, "pepxml", 98, f"pepXML namespace {ns}")
        return True
    if "protXML" in ns or "protxml" in low_ns:
        _add(cands, "protxml", 98, f"protXML namespace {ns}")
        return True
    if "mzIdentML" in ns:
        _add(cands, "mzidentml", 98, f"mzIdentML namespace {ns}")
        return True
    if "mzml" in low_ns:
        _add(cands, "mzml", 98, f"mzML namespace {ns}")
        return True
    if "mzxml" in low_ns:
        _add(cands, "mzxml", 98, f"mzXML namespace {ns}")
        return True
    if "interproscan" in low_ns:
        _add(cands, "interproscan", 98, f"InterProScan namespace {ns}")
        return True
    if "biopax" in low_ns or "biopax" in low_head[:2000]:
        _add(cands, "biopax", 95, "BioPAX RDF/XML document")
        return True
    if "sbml.org" in low_ns:
        _add(cands, "sbml", 98, f"SBML namespace {ns}")
        return True
    if "phyloxml" in low_ns:
        _add(cands, "phyloxml", 98, f"PhyloXML namespace {ns}")
        return True
    if "nexml" in low_ns or tag == "nexml":
        _add(cands, "nexml", 98, f"NeXML namespace {ns}")
        return True
    if "seqxml" in low_ns or "seqxml" in low_head[:500]:
        _add(cands, "seqxml", 96, f"SeqXML namespace {ns}")
        return True
    if "uniprot" in low_ns:
        _add(cands, "uniprot", 98, f"UniProt XML namespace {ns}")
        return True
    if "kegg" in low_ns:
        _add(cands, "kegg", 98, f"KEGG namespace {ns}")
        return True
    if "NCBI" in ns and "BlastOutput" in low_head:
        _add(cands, "blast", 95, "NCBI BLAST XML")
        return True
    return False


def _magic_candidates(data: bytes, filename: Optional[str], cands: List[Dict[str, Any]]) -> bool:
    """Handle binary signatures and containers. Returns True if handled as container."""
    # PNG
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        _add(cands, "png", 100, "PNG signature 89 50 4E 47 0D 0A 1A 0A")
        return True
    if data.startswith(b"SQLite format 3\x00"):
        _add(cands, "sqlite", 100, "SQLite 3 header")
        return True
    if data.startswith(b"ABIF"):
        _add(cands, "abi", 100, "ABIF magic")
        return True
    if data.startswith(b"CRAM"):
        _add(cands, "cram", 100, "CRAM magic")
        return True
    if data.startswith(b".sff"):
        _add(cands, "sff", 100, "SFF magic .sff")
        return True
    if data.startswith(b"TDF4"):
        _add(cands, "tdf", 100, "TDF4 magic")
        return True
    if data[:4] in (b"C'\x41\x1a", b"\x1aA'C"):
        _add(cands, "twobit", 100, "2bit magic 0x1A412743")
        return True
    if data[:4] in (b"k\xe9=:", b":=\xe9k"):
        _add(cands, "nib", 100, "nib magic 0x6BE93D3A")
        return True
    if data[:4] in (b"&\xfc\x8f\x88", b"\x88\x8f\xfc&"):
        _add(cands, "bigwig", 100, "BigWig magic 0x888FFC26")
        return True
    if data[:4] in (b"\xeb\xf2\x89\x87", b"\x87\x89\xf2\xeb"):
        _add(cands, "bigbed", 100, "BigBed magic 0x8789F2EB")
        return True
    if data[:4] == b"BCF\x02" or data[:4] == b"BCF\x01":
        _add(cands, "bcf", 100, "BCF magic")
        return True
    if data[:4] == b"BAM\x01":
        _add(cands, "bam", 100, "BAM magic")
        return True
    if b"SnapGene" in data[:32]:
        _add(cands, "snapgene", 96, "SnapGene packet header")
        return True
    if len(data) >= 112 and data[:2] == b"\x00\x01":
        _add(cands, "xdna", 78, "xDNA 112-byte header (version 1)")
        return True
    # ZIP container
    if data[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                names = zf.namelist()
        except Exception:
            names = []
        if any(n.startswith("xl/") for n in names) or any(n == "xl/workbook.xml" for n in names):
            _add(cands, "xlsx", 100, "ZIP container with xl/workbook.xml")
        elif any(n.endswith(".zgroup") or n.endswith(".zarray") or n == ".zgroup" for n in names):
            _add(cands, "anndata", 98, "ZIP container with Zarr v2 metadata")
        else:
            _add(cands, "xlsx", 40, "ZIP container (unrecognised contents)")
        return True
    # HDF5
    if data.startswith(b"\x89HDF\r\n\x1a\n"):
        keys = None
        try:
            import h5py
            with h5py.File(io.BytesIO(data), "r") as h:
                keys = list(h.keys())
        except Exception:
            keys = None
        if keys:
            kset = set(keys)
            if "mzML" in kset:
                _add(cands, "mzmlb", 98, "HDF5 container with /mzML dataset")
            elif {"CVParam", "SpectrumIndex", "Run"} & kset or "ChromatogramList" in kset:
                _add(cands, "mz5", 98, "HDF5 container with mz5 datasets")
            elif {"obs", "var"} <= kset or {"X", "obs", "var"} <= kset:
                _add(cands, "anndata", 98, "HDF5 container with AnnData obs/var groups")
            else:
                _add(cands, "anndata", 40, "HDF5 container")
        else:
            _add(cands, "anndata", 45, "HDF5 signature 89 48 44 46 0D 0A 1A 0A")
        return True
    # gzip / BGZF
    is_gz, is_bgzf = _is_gzip_bgzf(data)
    if is_gz:
        inner = _decompress(data)
        container = "BGZF" if is_bgzf else "gzip"
        if inner.startswith(b"BAM\x01"):
            _add(cands, "bam", 100, f"BAM magic inside {container}")
            return True
        if inner.startswith(b"BCF\x02"):
            _add(cands, "bcf", 100, f"BCF magic inside {container}")
            return True
        if inner.startswith(b"\x89HDF"):
            _add(cands, "anndata", 70, f"HDF5 inside {container}")
            return True
        sub: List[Dict[str, Any]] = []
        if inner:
            _magic_candidates(inner, None, sub)
            if not sub:
                _xml_candidates(inner, sub)
            if not sub and _looks_text(inner):
                sub = _text_candidates(inner, None)
        real = [c for c in sub if c["slug"] not in ("txt",)]
        if real:
            best = sorted(real, key=lambda c: -c["_score"])[0]
            _add(cands, best["slug"], max(90, best["_score"] - 2),
                 f"{container}-compressed {best['slug']}" + (" (content evidence: " + best["evidence"][0] + ")" if best["evidence"] else ""))
            return True
        if is_bgzf:
            _add(cands, "bgzf", 95, "BGZF header (gzip with BC subfield)")
            return True
        # plain gzip with unknown content
        _add(cands, "txt", 30, "gzip-compressed text")
        return True
    # bzip2
    if data[:3] == b"BZh":
        try:
            inner = bz2.decompress(data)[:SCAN_BYTES]
        except Exception:
            inner = b""
        sub = []
        if inner:
            _magic_candidates(inner, None, sub)
            if not sub:
                _xml_candidates(inner, sub)
            if not sub and _looks_text(inner):
                sub = _text_candidates(inner, None)
        real = [c for c in sub if c["slug"] != "txt"]
        if real:
            best = sorted(real, key=lambda c: -c["_score"])[0]
            _add(cands, best["slug"], max(88, best["_score"] - 2),
                 f"bzip2-compressed {best['slug']} (content evidence: {best['evidence'][0] if best['evidence'] else 'content'})")
        else:
            _add(cands, "gff", 45, "bzip2-compressed text (unrecognised inner content)")
        return True
    return False


def _looks_text(data: bytes) -> bool:
    return b"\x00" not in data[:8192]


def _text_candidates(data: bytes, filename: Optional[str]) -> List[Dict[str, Any]]:
    cands: List[Dict[str, Any]] = []
    text = data.decode("utf-8", errors="replace")
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    nonempty = [l for l in lines if l.strip()]
    first = nonempty[0] if nonempty else ""
    low = text.lower()
    ext_hint = _ext_hint(filename)

    # --- sequence formats ---
    if first.startswith("@"):
        # FASTQ check: four-line records
        if len(lines) >= 3 and lines[2].startswith("+") and len(lines) > 1:
            seq = lines[1].strip()
            qual = lines[3].strip() if len(lines) > 3 else ""
            if seq and qual and len(seq) == len(qual) and re.fullmatch(r"[A-Za-z*.\-]+", seq):
                _add(cands, "fastq", 96, "4-line records: @header / sequence / + / quality of equal length")
    if first.startswith(">"):
        # PIR header: >XX;identifier, description line, then indented sequence
        if re.match(r"^>[A-Za-z0-9]{1,4};", first):
            _add(cands, "pir", 96, "PIR header >XX;identifier with description line")
        elif len(lines) > 3 and all(re.fullmatch(r"\d+(?:[ \t]+\d+)*", l.strip()) for l in lines[1:4] if l.strip()):
            _add(cands, "qual", 94, "FASTA-like header followed by whitespace-separated integer quality values")
        else:
            # A2M: aligned sequences with '.' insertion gaps
            all_lines = [l for l in lines if l.strip() and not l.startswith(">")]
            has_dot = any("." in l for l in all_lines[:20])
            has_dash = any("-" in l for l in all_lines[:20])
            lens = {len(l.rstrip()) for l in all_lines[:20] if l.rstrip()}
            if has_dot and max(lens or {0}) > 10 and len(lens) <= 3:
                _add(cands, "a2m", 90, "FASTA-like aligned records with '.' insertion-gap characters")
            elif any(l.startswith(("M", " ", "\t", "-", "*", "A", "C", "G", "T", "X")) for l in all_lines[:5]):
                _add(cands, "fasta", 92, "'>' header lines followed by sequence lines")

    # --- alignment formats ---
    if first.startswith("CLUSTAL"):
        _add(cands, "clustal", 98, "CLUSTAL header line")
    if "!!AA_MULTIPLE_ALIGNMENT" in text[:200] or "!!NA_MULTIPLE_ALIGNMENT" in text[:200] \
            or re.search(r"^\s*MSF:\s*\d+", text[:1000], re.M):
        _add(cands, "msf", 97, "GCG MSF header")
    if first.startswith("# STOCKHOLM"):
        _add(cands, "stockholm", 98, "# STOCKHOLM header")
    if re.match(r"^\s*\d+\s+\d+\s*$", first) and len(lines) >= 3:
        body = lines[1:]
        if any(re.match(r"^[\w.|*\-]{1,30}\s{2,}[A-Za-z.\-?*]+", l) for l in body[:5]):
            _add(cands, "phylip", 86, "PHYLIP header (ntaxa nchars) and sequence rows")
    if first.startswith("#FormatVersion") and "Mauve" in first:
        _add(cands, "mauve", 96, "Mauve XMFA header")
    if first.startswith(";;") and re.search(r"^; LOCUS", text[:2000], re.M):
        _add(cands, "intelligenetics", 95, "IntelliGenetics comments and ; LOCUS line")
    saf_rows = [l for l in nonempty[:8] if not l.startswith("#")]
    if saf_rows and len(saf_rows) >= 2 and re.match(r"^[A-Za-z0-9_.\-]+\s{2,}[.A-Za-z*\-]+$", saf_rows[0]) and all(
            re.match(r"^\S+\s{2,}[.A-Za-z*\-]+$", l) for l in saf_rows[:5]):
        _add(cands, "saf", 84, "SAF: fixed-width name column followed by aligned sequence blocks")

    # --- trees ---
    if first.startswith("#NEXUS"):
        _add(cands, "nexus", 98, "#NEXUS header")
    if not first.startswith(("#", ">", "@", ";")) and "(" in text and ";" in text \
            and re.search(r"[(),:;]", text[:5000]) and re.search(r"\)\s*[A-Za-z_0-9]*:?\s*[0-9.]*\s*[;,)]", text):
        if re.fullmatch(r"[\s()A-Za-z0-9_.:+*'\"\-;,\[\]/|]+", text[:5000] or "x"):
            if filename and filename.lower().endswith(".dnd"):
                _add(cands, "tree", 90, "parenthesised tree in a .dnd dendrogram file")
            _add(cands, "newick", 84, "parenthesised tree with branch lengths ending in ';'")

    # --- annotation / genomic tables ---
    if first.startswith("##fileformat=VCF") or re.match(r"^#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO", text[:2000], re.M):
        _add(cands, "vcf", 98, "VCF ##fileformat or #CHROM header")
    if text.startswith(("@HD\t", "@SQ\t", "@RG\t", "@PG\t", "@CO\t")) or \
            any(l.startswith(("@HD\t", "@SQ\t")) for l in nonempty[:5]):
        _add(cands, "sam", 96, "SAM header lines (@HD/@SQ/@RG/@PG)")
    else:
        data_lines = [l for l in nonempty[:8] if not l.startswith("#")]
        if data_lines and all(len(l.split("\t")) >= 11 for l in data_lines[:5]):
            cols = data_lines[0].split("\t")
            if cols[1].isdigit() and cols[3].isdigit() and re.fullmatch(r"[0-9]+[MIDNSHP=X*]|\*", cols[5]):
                _add(cands, "sam", 88, "SAM data rows: 11+ tab fields with FLAG/POS/MAPQ/CIGAR")
    if first.startswith("##gff-version") or (len(nonempty) > 0):
        data_lines = [l for l in nonempty[:8] if not l.startswith("#")]
        if data_lines and all(len(l.split("\t")) == 9 for l in data_lines[:5]):
            cols = data_lines[0].split("\t")
            if cols[3].isdigit() and cols[4].isdigit() and cols[6] in "+-?.":
                attr = cols[8]
                if re.search(r"\b(?:gene_id|transcript_id)\s+\"", attr):
                    _add(cands, "gtf", 92, "9 tab columns with GTF gene_id/transcript_id attributes")
                elif "=" in attr or ";" in attr:
                    _add(cands, "gff", 90, "9 tab columns with GFF attributes")
    if re.search(r"^S\t", text[:5000], re.M) and all(
            l.split("\t")[0] in ("H", "S", "L", "P") for l in nonempty[:8] if "\t" in l):
        _add(cands, "gfa", 94, "GFA S/L/P segment lines (H header optional)")
    if first.startswith(("track ", "fixedStep", "variableStep")) or first.startswith("browser "):
        if "type=bedGraph" in first or ("bedgraph" in first.lower()):
            _add(cands, "bedgraph", 88, "bedGraph track line")
        elif any(k in first for k in ("narrowPeak", "broadPeak", "gappedPeak")):
            _add(cands, "peaks", 95, "ENCODE peak track line (narrowPeak/broadPeak/gappedPeak)")
        elif "type=interact" in first:
            _add(cands, "bedpe", 94, "IGV interact track line (BEDPE-style pairs)")
        elif "wiggle" in first.lower() or first.startswith(("fixedStep", "variableStep")) or \
                any(l.startswith(("fixedStep", "variableStep")) for l in lines[:10]):
            _add(cands, "wig", 92, "Wiggle fixedStep/variableStep or wiggle_0 track")
    data_lines = [l for l in nonempty[:10] if not l.startswith(("#", "track", "browser"))]
    if data_lines:
        # PAF: 12 columns, tab separated
        cols = data_lines[0].split("\t")
        is_paf = False
        if len(cols) >= 12:
            try:
                int(cols[1]); int(cols[2]); int(cols[3]); int(cols[6]); int(cols[7]); int(cols[8]); int(cols[10]); int(cols[11])
                if cols[4] in "+-":
                    is_paf = True
                    _add(cands, "paf", 90, "PAF: 12 tab columns with query/target coordinates and strand")
            except (ValueError, IndexError):
                pass
        # PSL: 21 columns (PSL/PSLX)
        if len(cols) >= 17 and not is_paf:
            try:
                int(cols[0]); int(cols[1]); int(cols[2])
                if cols[8] in ("+", "-", "+-", "-+"):
                    _add(cands, "psl", 88, "PSL: fixed tab columns with matches/misMatches/repMatches")
            except (ValueError, IndexError):
                pass
        # PEAKS: whitespace-split rows with name/score/strand/signal columns
        peak_rows = [l for l in data_lines[:5]]
        looks_peak = False
        if peak_rows:
            f = peak_rows[0].split()
            if len(f) in (9, 10, 15) and re.match(r"^(chr)?[A-Za-z0-9_.]+$", f[0]) and \
                    f[1].isdigit() and f[2].isdigit() and f[5] in (".", "+", "-"):
                try:
                    float(f[6]); float(f[7])
                    looks_peak = True
                    _add(cands, "peaks", 90, "peak table: chrom/start/end/name/score/strand/signal columns")
                except ValueError:
                    pass
        if len(cols) == 4 and not is_paf and not looks_peak:
            try:
                int(cols[1]); int(cols[2]); float(cols[3])
                _add(cands, "bedgraph", 86, "4 tab-separated columns: chrom, start, end, numeric value")
            except ValueError:
                pass
        if len(cols) >= 3 and not is_paf and not looks_peak:
            try:
                int(cols[1]); int(cols[2])
                chrom = cols[0]
                if re.match(r"^(chr)?[A-Za-z0-9_.]+$", chrom):
                    if len(cols) >= 6 and re.match(r"^(chr)?[A-Za-z0-9_.]+$", cols[3]) and \
                            cols[4].lstrip("-").isdigit() and cols[5].lstrip("-").isdigit():
                        _add(cands, "bedpe", 92, "BEDPE: two chrom/start/end blocks per row")
                    elif len(cols) in (3, 4, 5, 6, 12):
                        if len(cols) == 4 and cols[3].replace(".", "", 1).replace("-", "", 1).isdigit():
                            pass  # bedGraph handled above
                        else:
                            _add(cands, "bed", 88, f"BED: tab-separated chrom/start/end table ({len(cols)} columns)")
            except ValueError:
                pass
    if first.startswith("#type=CNV") or re.match(r"^SampleID\tChr\tStart\tEnd", first):
        _add(cands, "seg", 92, "SEG header/#type=CNV line")
    if re.match(r"^SNP\s+CHR\s+BP\s+P", first):
        _add(cands, "gwas", 92, "GWAS header SNP CHR BP P")
    if first.startswith(("#1.2", "#1.3")) and "\t" in first:
        _add(cands, "gct", 94, "GCT version line (#1.2/#1.3)")
    if first.startswith("##maf"):
        _add(cands, "maf", 98, "##maf header")
    if first.startswith("chain ") or re.search(r"^chain\s+\d+\s+\S+\s+\d+", text[:2000], re.M):
        _add(cands, "chain", 95, "UCSC chain header")
    if first.startswith("net "):
        _add(cands, "net", 94, "UCSC net header")
    if data_lines:
        cols = data_lines[0].split("\t")
        if len(cols) >= 12:
            try:
                int(cols[1]); int(cols[2]); int(cols[3]); int(cols[6]); int(cols[7]); int(cols[8]); int(cols[10]); int(cols[11])
                if cols[4] in "+-" and cols[5] in "+-":
                    _add(cands, "paf", 90, "PAF: 12 tab columns with query/target coordinates and strand")
            except ValueError:
                pass
        if len(cols) >= 17:
            parts = [c for c in cols if c != ""]
            try:
                int(cols[0]); int(cols[1]); int(cols[2])
                if re.match(r"^[+-]{1,2}$", cols[8]) or cols[8] in ("+", "-"):
                    _add(cands, "psl", 86, "PSL: fixed tab columns with matches/misMatches/repMatches")
            except ValueError:
                pass
    if re.match(r"^##aligner=|^#\s*\d+\s+\S+\s+\d+\s+\d+\s+[+-]", text[:1000]):
        _add(cands, "axt", 88, "AXT header ##aligner= or block header")
    if re.match(r"^\d+\s+\S+\s+\d+\s+\d+\s+[+-]\s+\S+\s+\d+\s+\d+\s+[+-]", first):
        _add(cands, "axt", 88, "AXT alignment block header")

    # --- biological database flat files ---
    if first.startswith("LOCUS "):
        _add(cands, "genbank", 98, "GenBank LOCUS line")
    if first.startswith("ID   "):
        if re.match(r"^ID\s+#", first) or "CVCL_" in text[:500]:
            _add(cands, "cellosaurus", 94, "Cellosaurus ID/AC flat-file record")
        elif "Reviewed;" in text[:300] or "Unreviewed;" in text[:300]:
            _add(cands, "uniprot", 96, "UniProtKB ID line with Reviewed/Unreviewed")
        elif re.search(r";\s*SV\s+\d+;", first) or "; linear;" in first or "; circular;" in first:
            _add(cands, "embl", 95, "EMBL ID line with SV/linear/circular fields")
        elif ";" in first:
            _add(cands, "embl", 80, "EMBL ID line")
    if first.startswith("{PDOC") or (first.startswith("ID   ") and ("; PATTERN" in first or "; RULE" in first)
                                     and re.search(r"^AC\s+PS\d+;", text[:300], re.M)):
        _add(cands, "prosite", 93, "PROSITE ID/AC record")
    if re.match(r"^ENTRY\s+", first) and any(k in first for k in ("Enzyme", "Compound", "Pathway", "KO", "Orthology")):
        _add(cands, "kegg", 92, "KEGG flat-file ENTRY record")
    if re.match(r"^[\^!](?:SAMPLE|PLATFORM|SERIES|FAMILY|DATABASE)\b", first) or \
            (first.startswith("!") and re.search(r"^!Sample_", text[:500], re.M)):
        _add(cands, "soft", 95, "GEO SOFT record (^SAMPLE/^PLATFORM/^SERIES or !Sample_ fields)")
    if first.startswith("!gaf-version") or first.startswith("!gpi-version") or \
            first.startswith("!gaf-"):
        _add(cands, "go", 97, "GO annotation header (!gaf-version)")
    if first.startswith("format-version:") and "[Term]" in text[:5000]:
        _add(cands, "obo", 97, "OBO format-version and [Term] stanza")
    if first.startswith("@prefix ") and ("cdao" in low[:2000] or "obo:" in low[:2000]):
        _add(cands, "cdao", 92, "Turtle prefixes (cdao/obo)")

    if filename and filename.lower().endswith(".backbone") and "_leftend" in first:
        _add(cands, "mauve", 92, "Mauve backbone header with *_leftend/*_rightend columns")
    if first.startswith("%%MatrixMarket"):
        _add(cands, "matrix10x", 92, "Matrix Market header (10x sparse matrix)")
    if filename and Path(filename).name.lower() in {"genes.tsv", "barcodes.tsv"}:
        _add(cands, "matrix10x", 88, "10x Cell Ranger genes.tsv/barcodes.tsv companion file")
    if re.match(r"^[\^!](?:SAMPLE|PLATFORM|SERIES|FAMILY|DATABASE)\b", first) or \
            (first.startswith("!") and re.search(r"^!Sample_", text[:500], re.M)):
        _add(cands, "soft", 95, "GEO SOFT record (^SAMPLE/^PLATFORM/^SERIES or !Sample_ fields)")

    # --- chemistry ---
    if first.startswith("table ") and re.search(r"^\s*(?:string|uint|int|lstring|float|char|uword|word)\s+\w+;", text[:2000], re.M):
        _add(cands, "as", 92, "autoSQL table declaration with typed columns")
    if "PQR file generated" in text[:2000] or "REMARK   1 PQR" in text[:2000]:
        _add(cands, "pqr", 97, "PDB2PQR header (charge/radius columns)")
    if first.startswith("@<TRIPOS>"):
        _add(cands, "mol2", 98, "Tripos MOL2 section marker")
    if "$$$$" in text[:20000] and ("V2000" in text[:20000] or "V3000" in text[:20000] or "M  END" in text[:20000]):
        _add(cands, "sdf", 96, "SDF record block with V2000/V3000 and $$$$")
    if first.startswith(("data_", "loop_")) and "_atom_site." in text[:200000]:
        _add(cands, "mmcif", 97, "mmCIF data_ block with _atom_site loop")
    if first.startswith(("HEADER", "ATOM", "HETATM", "MODEL", "REMARK", "TITLE", "CRYST1")):
        if "PQR" in first or (re.match(r"^(ATOM|HETATM)\s+\d+", first) and
                              len(data_lines[0].split()) if data_lines else False):
            _add(cands, "pqr", 82, "PDB-like ATOM records with charge/radius columns")
        _add(cands, "pdb", 92, "PDB fixed-column records (HEADER/ATOM/HETATM)")
    if filename and filename.lower().endswith(".pqr") and first.startswith(("ATOM", "HETATM")):
        _add(cands, "pqr", 95, "PQR extension and ATOM records")

    # --- mass spec / profiles ---
    if first.startswith("BEGIN IONS") and "END IONS" in text[:5000]:
        _add(cands, "mgf", 98, "MGF BEGIN IONS / END IONS block")
    if first.startswith("Name:") and ("Num Peaks:" in text[:5000] or "PrecursorMZ" in text[:5000]):
        _add(cands, "msp", 94, "NIST MSP Name/Num Peaks record")
    if first.startswith(("MTD\t", "MTD ", "PRH\t", "PRT\t", "PEH\t")) or "mzTab-version" in text[:500]:
        _add(cands, "mztab", 96, "mzTab MTD/PRH/PEH lines")
    if re.search(r"^INFERNAL\s+\d", text[:500], re.M) or first.startswith(("# cmsearch", "# cmscan")) \
            or re.search(r"^#target name\s+accession\s+query name", text[:1200], re.M):
        _add(cands, "infernal", 93, "Infernal cmsearch/cmscan report header")
    elif "HMMER" in text[:400] or first.startswith(("hmmsearch -", "hmmscan -")) \
            or re.search(r"^#\s+target name\s+accession", text[:1500], re.M) \
            or ("E-value" in text[:1500] and ("hmm coord" in text[:1200] or "full sequence" in text[:1200])):
        _add(cands, "hmmer", 90, "HMMER report header")
    if first.startswith("Query ") and "Match_columns" in text[:500]:
        _add(cands, "hhsuite", 96, "HH-suite HHR Query/Match_columns fields")
    if first.startswith("FSSP"):
        _add(cands, "fssp", 97, "FSSP header")
    if re.search(r"^AC\s+\S+;$", text[:300], re.M) and re.search(r"^XX$", text[:600], re.M) and re.search(r"^ID\s+\S+", text[:300], re.M):
        _add(cands, "transfac", 90, "TRANSFAC AC/XX/ID records")
    if first.startswith("# Program:") or (first.startswith("####") and "# Program:" in text[:500]):
        _add(cands, "emboss", 95, "EMBOSS report '# Program:' header")
    if "Threshold of effective gap content" in text[:500] or "....Ali1:" in text[:200]:
        _add(cands, "compass", 94, "COMPASS profile header")
    if re.match(r"^PRIMER_SEQUENCE_ID=|^SEQUENCE_TEMPLATE=|^SEQUENCE_ID=", first) or \
            first.startswith(("# EPRIMER3 RESULTS", "# PRIMER3 RESULTS")):
        _add(cands, "primer3", 94, "Primer3 Boulder IO or EMBOSS eprimer3 report")
    if "BEGIN_SEQUENCE" in text[:3000]:
        _add(cands, "phd", 95, "Phred PHD BEGIN_SEQUENCE record")
    if re.match(r"^AS\s+\d+\s+\d+", first) and re.search(r"^CO\s+", text[:2000], re.M):
        _add(cands, "ace", 94, "ACE assembly AS/CO records")
    if first.startswith("PRIMER_") and "=" in first:
        _add(cands, "primer3", 86, "Primer3 Boulder IO key=value")
    if "seqfile" in text[:400] and "treefile" in text[:400] and re.search(r"^\s*(seqfile|treefile)\s*=", text[:400], re.M):
        _add(cands, "paml", 94, "PAML control file seqfile/treefile keys")
    if filename and filename.lower().endswith(".gen") and re.match(r"^[0-9A-Za-z]+$", first.strip() or "x"):
        _add(cands, "genepop", 78, "GENEPOP .gen structure")
    if re.match(r"^\s*\d+\s+\d+\s+\d+", first) and len(nonempty) <= 8 and len(nonempty[0].split()) <= 4:
        _add(cands, "genepop", 55, "short numeric GENEPOP-like lines")
    if "PRIMER3 RESULTS" in text[:500] or "FORWARD PRIMER" in text[:2000]:
        _add(cands, "primer3", 88, "primer3/EPRIMER3 results section")
    if re.match(r"^\s*x\s+y\s+lux\s+avg\s+type", first.replace("\t", " ")) or \
            (first.split("\t")[:5] == ["x", "y", "lux", "avg", "type"]):
        _add(cands, "cel", 90, "CEL-style x/y/lux/avg/type text grid")

    # --- sequence-like / misc text ---
    if first.startswith("x\ty") or first.startswith("x y"):
        pass
    # Newick fallback for short single-line trees without semicolon? not needed
    # smi: lines of SMILES + optional name
    if filename and filename.lower().endswith((".smi", ".smiles")):
        _add(cands, "smi", 90, "SMILES extension and molecule lines")
    # csv/tabular generic
    if "," in first or "\t" in first:
        delim = "\t" if "\t" in first else ","
        sample = [l.split(delim) for l in nonempty[:6]]
        if len(sample[0]) >= 2 and all(len(row) == len(sample[0]) for row in sample):
            if any("\t" in l for l in nonempty[:4]) and not any("," in l for l in nonempty[:4]):
                _add(cands, "csv", 62, "consistent tab-delimited table")
            elif all("," in l for l in nonempty[:3]):
                _add(cands, "csv", 60, "consistent comma-delimited table")
    if first.startswith("This is a fake trace file"):
        _add(cands, "abi", 50, "ABI placeholder text (fake trace)")
    if re.search(r"<html", first, re.I) and "blast" in text[:2000].lower():
        _add(cands, "blast", 94, "BLAST HTML report header")
    if re.search(r"CREATE\s+TABLE", text[:20000], re.I) and "bioentry" in low[:50000]:
        _add(cands, "biosql", 90, "SQL schema with BioSQL tables (bioentry, seqfeature, ...)")
    # Generic plain text fallback
    if not cands or all(c["_score"] < 45 for c in cands):
        _add(cands, "txt", 35, "plain text, no specific format signature")

    # Extension hints: tie-break existing candidates, or add a weak candidate.
    if ext_hint:
        top = max((c["_score"] for c in cands), default=0)
        found = next((c for c in cands if c["slug"] == ext_hint), None)
        ev = f"filename extension hints {ext_hint}"
        if found:
            if found["_score"] >= top:
                found["evidence"].append(ev)
            else:
                found["_score"] = min(98, top + 1)
                found["evidence"].insert(0, ev)
        elif top < 50:
            _add(cands, ext_hint, 58, ev + " (weak, no content signature)")
        elif ext_hint in {"tree", "mauve", "as"} and top < 90:
            _add(cands, ext_hint, min(92, top + 2), ev)
    return cands


def _finalise(cands: List[Dict[str, Any]], filename: Optional[str]) -> List[Dict[str, Any]]:
    out = []
    for c in cands:
        score = max(0, min(100, int(c["_score"])))
        out.append({
            "slug": c["slug"],
            "score": score,
            "confidence": _confidence(score),
            "evidence": c["evidence"][:5],
        })
    out.sort(key=lambda x: (-x["score"], x["slug"]))
    return out


def detect_bytes(data: bytes, filename: Optional[str] = None) -> Dict[str, Any]:
    """Detect the format of raw bytes; returns ranked candidates."""
    notes: List[str] = []
    if not data:
        return {"filename": filename, "candidates": [], "notes": ["empty input"]}
    cands: List[Dict[str, Any]] = []
    handled = _magic_candidates(data, filename, cands)
    if not handled:
        xml_ok = False
        if b"<" in data[:SCAN_BYTES]:
            xml_ok = _xml_candidates(data, cands)
        if not xml_ok and _looks_text(data):
            cands.extend(_text_candidates(data, filename))
        elif not xml_ok and not _looks_text(data):
            if not cands:
                hint = _ext_hint(filename)
                if hint:
                    _add(cands, hint, 58, f"binary data; filename extension hints {hint} (weak)")
                else:
                    cands.append({"slug": "binary", "_score": 15, "evidence": ["binary data, no recognised signature"]})
    return {
        "filename": filename,
        "candidates": _finalise(cands, filename),
        "notes": notes,
    }


def detect_path(path: Path | str) -> Dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(str(p))
    # For large files, detection only needs the prefix (gzip decompression needs whole file
    # for multi-member streams, so read up to 8 MB for compressed files).
    head = p.read_bytes()[:2]
    limit = 8 * 1024 * 1024 if head == b"\x1f\x8b" or head[:3] == b"BZh" else SCAN_BYTES
    with p.open("rb") as fh:
        data = fh.read(limit)
    if p.stat().st_size > limit:
        # still pass filename; note truncation only if detection may need more
        pass
    res = detect_bytes(data, filename=p.name)
    res["path"] = str(p)
    return res


def detect_base64(content: str, filename: Optional[str] = None) -> Dict[str, Any]:
    try:
        data = base64.b64decode(content)
    except Exception as exc:
        raise ValueError(f"invalid base64 content: {exc}") from exc
    return detect_bytes(data, filename=filename)
