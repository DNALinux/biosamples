import base64

import pytest

from biosamples.detect import detect_bytes, detect_path

# Companion files stored in a folder whose content is a different format.
COMPANIONS = {
    "blastdb/UniVec_Core": "fasta",
    "maf/bigMaf.as": "as",
    "sff/E3MFGYR02_random_10_reads.fasta": "fasta",
    "sff/E3MFGYR02_random_10_reads.qual": "qual",
    "twobit/foo.2bit.fa": "fasta",
    "twobit/sequence.fa": "fasta",
    "abi/fake.ab1": "abi",
}


def test_detect_corpus_files(catalog_data):
    root = detect_path.__globals__["Path"](catalog_data["_root"])
    correct = 0
    failures = []
    for f in catalog_data["formats"]:
        slug = f["slug"]
        for fi in f["files"]:
            if fi["kind"] in ("index", "lfs-pointer"):
                continue
            rel = f"{slug}/{fi['path']}"
            p = root / rel
            res = detect_path(p)
            top = [c["slug"] for c in res["candidates"][:3]]
            if rel in COMPANIONS:
                assert top and top[0] == COMPANIONS[rel], (rel, top)
                continue
            if top and top[0] == slug:
                correct += 1
            else:
                failures.append((rel, top))
    assert not failures, failures[:20]
    assert correct > 340


KEY_BYTES = [
    ("fastq", "fastq/example.fastq"),
    ("sam", "sam/sam1.sam"),
    ("vcf", "vcf/example.g.vcf"),
    ("vcf", "vcf/HiSeq.10000.vcf.bgz"),
    ("bam", "bam/ex1.bam"),
    ("cram", "cram/range.cram"),
    ("bcf", "bcf/serialization_test.bcf"),
    ("genbank", "genbank/cor6_6.gb.bgz"),
    ("pdb", "pdb/pdb1apk.ent.gz"),
    ("gff", "gff/TAIR10_GFF3_genes.gff.bz2"),
    ("axt", "axt/chr1_GL456213_random.mm10.rn5.net.axt.gz"),
    ("net", "net/hg38.panTro6.net.gz"),
    ("sff", "sff/E3MFGYR02_random_10_reads.sff.gz"),
    ("bgzf", "bgzf/bgziptest.txt.gz"),
    ("png", "png/scatter.png"),
    ("sqlite", "sqlite/PythonU.db"),
    ("xlsx", "xlsx/sampledata.xlsx"),
    ("anndata", "anndata/adata.zarr.zip"),
    ("mz5", "mz5/tiny.pwiz.1.1.mz5"),
    ("mzmlb", "mzmlb/tiny.pwiz.1.1.mzMLb"),
    ("bigwig", "bigwig/test_fixedStep.bigwig"),
    ("bigbed", "bigbed/bed12.bb"),
    ("twobit", "twobit/foo.2bit"),
    ("nib", "nib/test_even_bigendian.nib"),
    ("tdf", "tdf/wholeGenomeTest.tdf"),
    ("abi", "abi/310.ab1"),
    ("snapgene", "snapgene/sample-d.dna"),
    ("mzml", "mzml/tiny.pwiz.1.1.mzML"),
    ("mzxml", "mzxml/testdata.mzXML"),
    ("mzidentml", "mzidentml/55merge_omssa.mzid"),
    ("pepxml", "pepxml/mascot.pepxml"),
    ("protxml", "protxml/example.prot.xml"),
    ("phyloxml", "phyloxml/example.xml"),
    ("nexml", "nexml/trees.xml"),
    ("seqxml", "seqxml/dna_example.xml"),
    ("sbml", "sbml/events.xml"),
    ("biopax", "biopax/hcyc.owl"),
    ("kegg", "kegg/ko00010.xml"),
    ("interproscan", "interproscan/test_001.xml"),
    ("blast", "blast/sampleXblast.xml"),
    ("entrez", "entrez/einfo1.xml"),
    ("uniprot", "uniprot/Q9JJE1.xml"),
    ("uniprot", "uniprot/P60137.txt"),
    ("fasta", "fasta/example.fasta"),
    ("newick", "newick/nj.tre"),
    ("nexus", "nexus/test_Nexus_input.nex"),
    ("mztab", "mztab/MTBLS2.mztab"),
    ("mgf", "mgf/testdata.mgf"),
    ("sdf", "sdf/cantest.sdf"),
    ("pdb", "pdb/1CRN.pdb"),
    ("mmcif", "mmcif/1UBQ.cif"),
    ("obo", "obo/go-basic.obo"),
    ("fastq", "fastq/solexa_example.fastq"),
]


@pytest.mark.parametrize("expected,rel", KEY_BYTES)
def test_detect_by_content_without_filename(catalog_data, expected, rel):
    data = (catalog_data["_root"] and (__import__("pathlib").Path(catalog_data["_root"]) / rel)).read_bytes()
    res = detect_bytes(data)  # filename deliberately None
    cands = res["candidates"]
    assert cands, rel
    assert cands[0]["slug"] == expected, (rel, cands[:3])
    assert cands[0]["confidence"] in ("high", "medium", "low")


def test_detect_base64_and_unknown(tmp_path):
    from biosamples.detect import detect_base64
    b64 = base64.b64encode(b"@r1\nACGT\n+\nIIII\n").decode()
    res = detect_base64(b64, filename="x.fastq")
    assert res["candidates"][0]["slug"] == "fastq"
    assert detect_bytes(b"\x00\x01\x02\x03\xff\xfe")["candidates"][0]["slug"] == "binary"
    plain = detect_bytes(b"just some words with no structure\n")
    assert plain["candidates"][0]["slug"] == "txt"
    assert plain["candidates"][0]["confidence"] == "low"
