[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25534037.svg)](https://doi.org/10.5281/zenodo.25534037)

# biosamples

A reference collection of real sample files for every bioinformatics file format — one folder per format, with different kinds/variants of that format inside. It is part of the [DNALinux](https://dnalinux.com/) project.

Use it as a test corpus for parsers, scripts and pipelines: every file is a real file pulled from real tools, public repos and public data repositories (sources listed under each folder below).

## Layout: one folder per file format

| Folder | Format | Sources |
|---|---|---|
| [`fasta/`](fasta/) | FASTA (nucleotide, protein, CDS, feature, vector, PDB-derived, multi-record, genome-scale, raw sequence dumps) | [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio), [biopython/biopython](https://github.com/biopython/biopython) `Tests` |
| [`fastq/`](fastq/) | FASTQ (Sanger Phred+33, Solexa, early Illumina, gzip/bgzip-compressed) | Py4Bio, Biopython `Tests/Quality` |
| [`sam/`](sam/) | SAM (text alignments) | Py4Bio, Biopython `Tests` |
| [`bam/`](bam/) | BAM (BGZF binary) + `.bai`/`.csi` index | Py4Bio, Biopython, [samtools/htslib](https://github.com/samtools/htslib), [samtools/samtools](https://github.com/samtools/samtools) |
| [`cram/`](cram/) | CRAM + `.crai` index | htslib, samtools |
| [`vcf/`](vcf/) | VCF (plain, bgzipped, phased, structural variants, gVCF) + `.tbi`, `.csi`, `.idx` indexes | htslib, [samtools/bcftools](https://github.com/samtools/bcftools), [samtools/htsjdk](https://github.com/samtools/htsjdk) |
| [`bcf/`](bcf/) | BCF2 + `.csi`/`.idx` | htsjdk, htslib |
| [`genbank/`](genbank/) | GenBank/GenPept flat files (`.gb`, `.gp`, `.gbk`) | Py4Bio, Biopython `Tests/GenBank` |
| [`embl/`](embl/) | EMBL and IMGT flat files | Biopython `Tests/EMBL` |
| [`uniprot/`](uniprot/) | UniProtKB flat file (`.txt`) and UniProt XML | Py4Bio, Biopython `Tests/SwissProt` |
| [`gff/`](gff/) | GFF2/GFF3 (`.gff`, `.gff3`, bgzipped) | Py4Bio, [igvteam/igv](https://github.com/igvteam/igv) testdata |
| [`gtf/`](gtf/) | GTF/GFF2 gene models | igv testdata |
| [`gfa/`](gfa/) | GFA 1 and 2 (assembly graph format) | Biopython `Tests/GFA` |
| [`paf/`](paf/) | PAF (minimap2 pairwise alignment) | igv testdata |
| [`twobit/`](twobit/) | UCSC 2bit (whole genome `sacCer3.2bit` and toy examples + `.fa` twin) | [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/), Biopython `Tests/TwoBit` |
| [`nib/`](nib/) | UCSC `.nib` (big- and little-endian) | Biopython `Tests/Nib` |
| [`bigwig/`](bigwig/) | BigWig (`.bw`) | igv testdata |
| [`bigbed/`](bigbed/) | BigBed (`.bb`: bed, genePred, chain, psl, narrowPeak, chromAlias schemas) | Biopython `Tests/Blat`, igv testdata |
| [`as/`](as/) | UCSC autoSQL (`.as` schemas for bigBed) | Biopython `Tests/Blat` |
| [`bed/`](bed/) | BED (bed12, bed3…) | Biopython `Tests/Blat` |
| [`bedgraph/`](bedgraph/) | BedGraph tracks | igv testdata |
| [`wig/`](wig/) | UCSC Wiggle | igv testdata |
| [`bedpe/`](bedpe/) | BEDPE (interactions/SVs + interaction track) | igv testdata |
| [`peaks/`](peaks/) | ENCODE narrowPeak / broadPeak / gappedPeak | igv testdata |
| [`chain/`](chain/) | UCSC chain (liftover chains) | Biopython `Tests/Blat` |
| [`net/`](net/) | UCSC net (whole hg38→panTro6 genome) | UCSC hgdownload |
| [`axt/`](axt/) | UCSC AXT alignments | UCSC hgdownload |
| [`psl/`](psl/) | UCSC PSL / PSLX (BLAT output) | Biopython `Tests/Blat` |
| [`maf/`](maf/) | UCSC MAF multiple alignments | Biopython `Tests/MAF`, igv testdata |
| [`seg/`](seg/) | Genome SEG (copy-number segmentation) | igv testdata |
| [`gwas/`](gwas/) | IGV GWAS association format | igv testdata |
| [`tdf/`](tdf/) | IGV TDF (tile density data) | igv testdata |
| [`gct/`](gct/) | Broad GeneClusterText (`.gct`) | igv testdata |
| [`matrix10x/`](matrix10x/) | 10x Cell Ranger matrix trio (`matrix.mtx`, `genes.tsv`, `barcodes.tsv`) | [10x Genomics](https://cf.10xgenomics.com/) PBMC3k |
| [`anndata/`](anndata/) | AnnData (`h5ad` HDF5 and `zarr.zip`) | [scverse/anndata](https://github.com/scverse/anndata) tests |
| [`blast/`](blast/) | BLAST+ outputs (XML, HTML) | Py4Bio |
| [`blastdb/`](blastdb/) | BLAST protein database (UniVec_Core + `.nhr` `.nin` `.nsq` indexes) | Py4Bio |
| [`clustal/`](clustal/) | Clustal alignments (ClustalW, MUSCLE, ProbCons, MAFFT-style, ProMals3D) | Py4Bio, Biopython `Tests/Clustalw` |
| [`a2m/`](a2m/) | A2M/HMM-aligned alignments | Biopython `Tests/Clustalw` |
| [`msf/`](msf/) | GCG/MSF alignments | Biopython `Tests/msf` |
| [`saf/`](saf/) | SAF alignments | Biopython `Tests/Saf` |
| [`mauve/`](mauve/) | Mauve XMFA alignments + backbone | Biopython `Tests/Mauve` |
| [`intelligenetics/`](intelligenetics/) | IntelliGenetics/MASE alignments | Biopython `Tests/IntelliGenetics` |
| [`pir/`](pir/) | NBRF/PIR | Biopython `Tests/NBRF` |
| [`stockholm/`](stockholm/) | Stockholm alignments (incl. Pfam seed) | Biopython `Tests/Stockholm` |
| [`phylip/`](phylip/) | PHYLIP (sequential, interleaved, extended `.phyx`) | Py4Bio, Biopython |
| [`newick/`](newick/) | Newick trees (`.nwk`, `.tre`) | Biopython `Tests/Nexus`, `Tests/TreeConstruction` |
| [`nexus/`](nexus/) | NEXUS trees/characters | Biopython `Tests/Nexus` |
| [`phyloxml/`](phyloxml/) | phyloXML | Biopython `Tests/PhyloXML` |
| [`nexml/`](nexml/) | NeXML | Biopython `Tests/NeXML` |
| [`cdao/`](cdao/) | CDAO | Biopython `Tests/CDAO` |
| [`tree/`](tree/) | Clustal dendrogram files (`.dnd`) | Py4Bio |
| [`ace/`](ace/) | Consed ACE assembly (incl. `.cap.ace`) | Py4Bio, Biopython `Tests/Ace` |
| [`phd/`](phd/) | Phred PHD (Sanger, 454, Solexa variants) | Py4Bio, Biopython `Tests/Phd` |
| [`qual/`](qual/) | PHRED quality files (`.qual`) | Biopython `Tests/Quality` |
| [`abi/`](abi/) | ABIF chromatograms (`.ab1`) + ABI-FASTA `test.fsa` | Biopython `Tests/Abi` |
| [`sff/`](sff/) | 454/Roche SFF flowgram files (+ exported FASTA/QUAL pair) | Biopython `Tests/Roche` |
| [`sdf/`](sdf/) | Structure data files (chemistry) | [openbabel/openbabel](https://github.com/openbabel/openbabel) tests |
| [`smi/`](smi/) | SMILES (`.smi`) | openbabel tests |
| [`mol2/`](mol2/) | Tripos MOL2 (ligand and protein) | openbabel tests |
| [`pdb/`](pdb/) | PDB structures (`.pdb`, `gzipped .ent`) | Py4Bio, [RCSB PDB](https://files.rcsb.org/) |
| [`mmcif/`](mmcif/) | mmCIF structure files | RCSB PDB |
| [`pqr/`](pqr/) | PQR (charge/radius) trajectories | Biopython `Tests/PQR` |
| [`fssp/`](fssp/) | FSSP structure alignments | Biopython `Tests/FSSP` |
| [`xdna/`](xdna/) | SnapGene-compatible DNA viewer files (`.xdna`) | Biopython `Tests/Xdna` |
| [`gck/`](gck/) | GeneConstructionKit (`.gck`) | Biopython `Tests/Gck` |
| [`snapgene/`](snapgene/) | SnapGene `.dna` files | Biopython `Tests/SnapGene` |
| [`hmmer/`](hmmer/) | HMMER text/tabular/domtblout outputs + `.ali` profile alignment | Biopython `Tests/Hmmer` |
| [`infernal/`](infernal/) | Infernal CMsearch/CMscan text+tab files | Biopython `Tests/Infernal` |
| [`hhsuite/`](hhsuite/) | HH-suite `.hhr` reports | Biopython `Tests/HHsuite` |
| [`compass/`](compass/) | COMPASS profiles | Biopython `Tests/Compass` |
| [`prosite/`](prosite/) | PROSITE patterns and documents | Biopython `Tests/Prosite` |
| [`interproscan/`](interproscan/) | InterProScan XML output | Biopython `Tests` |
| [`go/`](go/) | GO annotation: GAF, GPI, gene-association | Biopython `Tests/UniProt` |
| [`obo/`](obo/) | OBO ontologies (full GO `go-basic.obo`) | [Gene Ontology Consortium](http://purl.obolibrary.org/obo/go/go-basic.obo) |
| [`soft/`](soft/) | GEO SOFT records (samples, platforms, series, families) | Biopython `Tests/Geo` |
| [`cel/`](cel/) | Affymetrix CEL microarray files (v3 and v4) | Py4Bio, Biopython `Tests/Affy` |
| [`primer3/`](primer3/) | Primer3 input/output records | Py4Bio, Biopython `Tests/Emboss` |
| [`emboss/`](emboss/) | EMBOSS pairwise alignment reports (needle/water/matcher) | Biopython `Tests/Emboss` |
| [`kegg/`](kegg/) | KEGG records + KGML pathway XML | Biopython `Tests/KEGG` |
| [`entrez/`](entrez/) | NCBI E-utilities XML (einfo, elink, efetch, biosample) | Biopython `Tests/Entrez` |
| [`seqxml/`](seqxml/) | SeqXML (DNA, RNA, protein) | Biopython `Tests/SeqXML` |
| [`genepop/`](genepop/) | GENEPOP population data (`.gen`) | Biopython `Tests/PopGen` |
| [`paml/`](paml/) | PAML control files (`.ctl`) | Biopython `Tests/PAML` |
| [`biosql/`](biosql/) | BioSQL schema SQL | Biopython `Tests/BioSQL` |
| [`sbml/`](sbml/) | SBML L3 models | [sbmlteam/libsbml](https://github.com/sbmlteam/libsbml) sample-models |
| [`biopax/`](biopax/) | BioPAX OWL pathways | [BioPAX/Paxtools](https://github.com/BioPAX/Paxtools) tests |
| [`mzml/`](mzml/) | mzML spectra (ProteoWizard + matchms) | [ProteoWizard/pwiz](https://github.com/ProteoWizard/pwiz), [matchms/matchms](https://github.com/matchms/matchms) |
| [`mzxml/`](mzxml/) | mzXML (legacy) | matchms |
| [`mzmlb/`](mzmlb/) | mzMLb (HDF5 container) | pwiz |
| [`mz5/`](mz5/) | mz5 | pwiz |
| [`mgf/`](mgf/) | MGF peak lists | matchms |
| [`msp/`](msp/) | NIST MSP spectral libraries | matchms |
| [`mzidentml/`](mzidentml/) | mzIdentML peptide-spectrum matches | [HUPO-PSI/mzIdentML](https://github.com/HUPO-PSI/mzIdentML) examples |
| [`mztab/`](mztab/) | mzTab results tables | [HUPO-PSI/mzTab](https://github.com/HUPO-PSI/mzTab) examples |
| [`pepxml/`](pepxml/) | pepXML | HUPO-PSI (`Mascot` example), [Noble-Lab/crema](https://github.com/Noble-Lab/crema) |
| [`protxml/`](protxml/) | protXML protein inference results | pwiz `example_data` |
| [`cellosaurus/`](cellosaurus/) | Cellosaurus cell-line records | Biopython `Tests/Cellosaurus` |
| `csv/`, `xlsx/`, `txt/`, `png/`, `sqlite/` | Common supporting types (tables, spreadsheets, plain text, plots, a SQLite DB) | Py4Bio |
| [`bgzf/`](bgzf/) | BGZF blocks with `.gzi` companion index | htslib |

Notes:

- FASTQ/FASTA variants by encoding, wrapping and record style live inside their folders (e.g. `misc_dna_original_sanger.fastq` vs. `sanger_93.fastq` vs. `illumina_faked.fastq`).
- Index files live next to their own data format (`.bai` in `bam/`, `.csi` in `bcf/`, `.tbi/.csi/.idx` in `vcf/`, `.crai` in `cram/`, `.gzi` in `bgzf/`, `.fai` in `fasta/`).
- `sacCer3.2bit` (~3 MB) and the 10x single-cell matrix (`matrix10x/` ~28 MB) are real full-scale data; everything else is small.

## Seed contents (Py4Bio)

The initial commit (`f4491e7`) came from [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio)'s `samples/` directory, split into the format folders above. Two entries weren't copied: `samples.tar.bz2` (a tarball duplicating everything) and the empty `bioinfo/` placeholder directory — the 13 NCBI FASTA files inside `bioinfo/seqs/` are kept as `fasta/bioinfo/`.

## Sources

All files come from (in order of commits):

1. [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio) `samples/`
2. [biopython/biopython](https://github.com/biopython/biopython) `Tests/` (184 files, mostly small fixtures)
3. [samtools/htslib](https://github.com/samtools/htslib), [samtools/samtools](https://github.com/samtools/samtools) and [samtools/bcftools](https://github.com/samtools/bcftools) test data
4. [samtools/htsjdk](https://github.com/samtools/htsjdk) variant test resources
5. [igvteam/igv](https://github.com/igvteam/igv) testdata
6. [ProteoWizard/pwiz](https://github.com/ProteoWizard/pwiz), [HUPO-PSI](https://github.com/HUPO-PSI), [matchms/matchms](https://github.com/matchms/matchms) proteomics/metabolomics samples
7. [RCSB PDB](https://www.rcsb.org/) (1CRN, 1UBQ), [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/) (sacCer3.2bit, AXT, NET), [Gene Ontology](http://geneontology.org/) (`go-basic.obo`)
8. [sbmlteam/libsbml](https://github.com/sbmlteam/libsbml), [BioPAX/Paxtools](https://github.com/BioPAX/Paxtools), [openbabel/openbabel](https://github.com/openbabel/openbabel), [scverse/anndata](https://github.com/scverse/anndata), [10x Genomics](https://cf.10xgenomics.com/) samples

If you want any file added or replaced (bigger real-world examples, other variants), grab a file from the source and drop it in the matching folder.

## How to Cite

If you use biosamples in your research, please cite:

> Bassi, S., & González, V. (2026). biosamples [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25534037

## Container, skill and web app

This repository also ships a containerized reference skill and service for the corpus:
an MCP server for Claude/agents, a browsable web app, a REST API, format detection with
confidence and evidence, structural validation, and test-fixture export.

```bash
docker build -t biosamples .
docker run --rm -p 8000:8000 -v "$PWD/work:/work" biosamples
# browse http://localhost:8000  ·  REST API at /api  ·  MCP (streamable HTTP) at /mcp
```

Other entry points in the same image:

```bash
# MCP over stdio (for Claude Code / Agent SDK MCP config)
docker run -i --rm -v "$PWD/work:/work" biosamples mcp

# export real samples as test fixtures
docker run --rm -v "$PWD/work:/work" biosamples fixture fastq --out /work/fastq

# CLI detection / validation against local files
biosamples detect fastq/example.fastq
biosamples validate fastq/example.fastq --format fastq
```

The `skill/biosamples/` folder is a Claude skill (`SKILL.md` plus generated
`references/format-index.md` and `references/formats/<slug>.md` copies) that tells the
agent how to use the MCP tools and falls back to the bundled READMEs. Copy or symlink it
into `~/.claude/skills/biosamples` and add the container MCP server, for example:

```json
{
  "mcpServers": {
    "biosamples": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-v", "/absolute/path/to/work:/work", "biosamples", "mcp"]
    }
  }
}
```

Or connect over HTTP once the container is serving on port 8000: URL
`http://localhost:8000/mcp/`.

Development without Docker:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
biosamples build-catalog        # writes catalog/catalog.json and skill references
pytest
biosamples serve                # web app + REST + HTTP MCP on :8000
```

MCP tools: `list_formats`, `search_formats`, `get_format`, `list_samples`,
`read_sample`, `detect_format`, `validate_file`, `export_fixture`, `export_fixtures`.
REST endpoints mirror them (`/api/formats`, `/api/formats/<slug>`, `/api/search`,
`/api/detect`, `/api/validate`, `/api/fixtures`, `/healthz`).
