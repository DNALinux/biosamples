import gzip
from pathlib import Path

import pytest

from biosamples import config
from biosamples.validate import validate_bytes, validate_path

CORPUS = config.corpus_root()

COMPANIONS = {
    "maf/bigMaf.as",
    "sff/E3MFGYR02_random_10_reads.fasta",
    "sff/E3MFGYR02_random_10_reads.qual",
    "twobit/foo.2bit.fa",
    "twobit/sequence.fa",
    "abi/fake.ab1",  # documented fake trace file, not ABIF
}


def test_validate_corpus_samples(catalog_data):
    root = Path(catalog_data["_root"])
    failures = []
    checked = 0
    for f in catalog_data["formats"]:
        slug = f["slug"]
        for fi in f["files"]:
            if fi["kind"] in ("index", "lfs-pointer"):
                continue
            rel = f"{slug}/{fi['path']}"
            if rel in COMPANIONS:
                continue
            p = root / rel
            res = validate_path(p, slug)
            checked += 1
            assert res["supported"], (rel, res)
            if not res["valid"]:
                failures.append((rel, res["errors"]))
    assert not failures, failures[:20]
    assert checked > 340


def test_fastq_valid_and_corrupt():
    good = b"@r1\nACGT\n+\nIIII\n@r2\nTT\n+\nI!\n"
    res = validate_bytes(good, "fastq")
    assert res["valid"] and res["errors"] == []
    bad_len = b"@r1\nACGT\n+\nIII\n"
    res = validate_bytes(bad_len, "fastq")
    assert res["valid"] is False
    assert any("sequence 4 vs quality 3" in e for e in res["errors"])
    bad_header = b"r1\nACGT\n+\nIIII\n"
    assert validate_bytes(bad_header, "fastq")["valid"] is False
    # wrapped lines are accepted
    wrapped = b"@r1\nAC\nGT\n+\nII\nII\n"
    assert validate_bytes(wrapped, "fastq")["valid"] is True


def test_gzip_and_bgzf():
    inner = (CORPUS / "fastq/example.fastq").read_bytes()
    res = validate_bytes(gzip.compress(inner), "fastq")
    assert res["valid"]
    assert any(c["name"] == "gzip" for c in res["checks"])
    bgzf = (CORPUS / "bgzf/bgziptest.txt.gz").read_bytes()
    res = validate_bytes(bgzf, "bgzf")
    assert res["valid"]
    # corrupt a block CRC / length
    broken = bgzf[:18] + b"\x00\x00" + bgzf[20:]
    res = validate_bytes(broken, "bgzf")
    assert res["valid"] is False


def test_xml_validation():
    xml = (CORPUS / "mzml/tiny.pwiz.1.1.mzML").read_bytes()
    assert validate_bytes(xml, "mzml")["valid"]
    assert validate_bytes(xml[:-40], "mzml")["valid"] is False
    assert validate_bytes(b"<notxml>", "mzml")["valid"] is False
    wrong = (CORPUS / "phyloxml/example.xml").read_bytes()
    res = validate_bytes(wrong, "mzml")
    assert res["valid"] is False
    assert any("root" in e for e in res["errors"])


def test_gff_sam_vcf_bed_corruptions():
    gff = (CORPUS / "gff/canonical.eden.sorted.gff3").read_bytes()
    assert validate_bytes(gff, "gff")["valid"]
    bad = b"chr1\tsrc\tgene\t10\t20\n"
    res = validate_bytes(bad, "gff")
    assert res["valid"] is False and "columns" in res["errors"][0]
    sam = (CORPUS / "sam/sam1.sam").read_bytes()
    assert validate_bytes(sam, "sam")["valid"]
    bad_sam = b"r1\t0\tchr1\t10\t60\t10Z\t*\t0\t0\tACGT\tIIII\n"
    res = validate_bytes(bad_sam, "sam")
    assert res["valid"] is False and any("CIGAR" in e for e in res["errors"])
    vcf = b"##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\nchr1\t10\t.\tA\tT\t50\tPASS\tDP=5\n"
    assert validate_bytes(vcf, "vcf")["valid"]
    bad_vcf = vcf.replace(b"chr1\t10", b"chr1\tnotanint")
    assert validate_bytes(bad_vcf, "vcf")["valid"] is False
    bed = b"chr1\t10\t20\tname\t0\t+\n"
    assert validate_bytes(bed, "bed")["valid"]
    assert validate_bytes(b"chr1\t20\t10\n", "bed")["valid"] is False


def test_png_magic_and_crc():
    png = (CORPUS / "png/scatter.png").read_bytes()
    assert validate_bytes(png, "png")["valid"]
    bad_sig = b"\x00" + png[1:]
    res = validate_bytes(bad_sig, "png")
    assert res["valid"] is False
    # flip a byte in IHDR payload -> CRC failure
    corrupted = png[:20] + bytes([png[20] ^ 0xFF]) + png[21:]
    res = validate_bytes(corrupted, "png")
    assert res["valid"] is False


def test_unsupported_and_auto():
    res = validate_bytes(b"hello", format_slug="no-such-format")
    assert res["supported"] is False
    assert res["valid"] is None
    assert "no structural validator" in res["warnings"][0]
    res = validate_bytes(b"@r1\nACGT\n+\nIIII\n", format_slug="auto")
    assert res["format"] == "fastq"
    assert res["detected"] == "fastq"
    assert res["valid"] is True


def test_documented_quirks_are_warnings():
    res = validate_bytes((CORPUS / "gct/affy_human.gct").read_bytes(), "gct")
    assert res["valid"] is True
    assert any("header says 75 rows" in w for w in res["warnings"])
    res = validate_bytes((CORPUS / "msf/DOA_prot.msf").read_bytes(), "msf")
    assert res["valid"] is True
    assert any("MSF: 62" in w for w in res["warnings"])
    res = validate_bytes((CORPUS / "vcf/vcfexampleV3.2.vcf").read_bytes(), "vcf")
    assert res["valid"] is True
    assert any("non-standard header" in w for w in res["warnings"])
