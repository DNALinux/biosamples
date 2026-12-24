# biosamples format index

Generated from the corpus READMEs. Each link points to a local copy of the
folder README with the format walkthrough, gotchas, sources, and the list of
sample files.

| Folder | Format | Files | Summary |
|---|---|---|---|
| [`a2m/`](formats/a2m.md) | A2M | 2 | A2M ('alignment to model' — a HMM-flavoured alignment format) uses lowercase for insert columns and uppercase/gap for match columns, so a master HMM's consen... |
| [`abi/`](formats/abi.md) | ABIF chromatograms | 5 | ABIF (Applied Biosystems Inc. Format) is the binary container for Sanger capillary sequencing traces: peak intensity arrays, sample metadata and the sequence... |
| [`ace/`](formats/ace.md) | Consed ACE | 3 | ACE is the assembly file format written by phrap and read by the Consed auto-finishing editor (Gordon et al. 1998): contigs ('CO' records), their reads ('AF'... |
| [`anndata/`](formats/anndata.md) | AnnData (h5ad / zarr) | 2 | AnnData is the scverse single-cell container: an HDF5 file (`.h5ad`) or zarr store holding an expression matrix plus per-cell and per-gene annotations and em... |
| [`as/`](formats/as.md) | AutoSQL | 3 | .as files declare, in a small SQL-like language written by Jim Kent, the EXTRA columns of a BigBed/BigWig track — the schema that lets `bigBedInfo`/`bigBedTo... |
| [`axt/`](formats/axt.md) | AXT | 1 | AXT (alignment eXTenTion?) stores pairwise, gap-containing alignments — one record per alignment block with its quality score ('match/mismatch summary', from... |
| [`bam/`](formats/bam.md) | BAM | 14 | BAM is the BGZF (blocked gzip) compressed binary form of SAM: it keeps every alignment field of SAM but shrinks the file ~5× and allows fast random access th... |
| [`bcf/`](formats/bcf.md) | BCF2 | 6 | BCF (Variant Call Format's binary counterpart, version 2) stores the same information as VCF but in a compact BGZF-based binary stream with dictionary-encode... |
| [`bed/`](formats/bed.md) | BED | 3 | BED (Browser Extensible Data) is the UCSC Genome Browser's tab-delimited interval format (chrom, start, end are the first three mandatory columns; bedN adds... |
| [`bedgraph/`](formats/bedgraph.md) | BedGraph | 2 | BedGraph is BED with a fourth data-value column plus an optional `track type=bedGraph` header — the modern replacement of the older Wiggle format for dense p... |
| [`bedpe/`](formats/bedpe.md) | BEDPE | 2 | BEDPE (from bedtools, ~2010) extends BED to pairs of genome intervals — designed for translocation-style structural variants and 3D-genome contacts; the `.hi... |
| [`bgzf/`](formats/bgzf.md) | BGZF | 2 | BGZF (Blocked GNU Zip Format, part of the 2009 hts-specs) is gzip composed of 64 KB blocks carrying extra `BC` fields, enabling indexed random access for BAM... |
| [`bigbed/`](formats/bigbed.md) | BigBed | 6 | BigBed indexes BED-style annotations in an on-disk B-tree, created with `bedToBigBed` (Kent et al. 2010). The schema of the extra columns is declared in an a... |
| [`bigwig/`](formats/bigwig.md) | BigWig | 3 | BigWig (Kent et al., 2010, Bioinformatics/Oxford; 'bigWig and bigBed: enabling browsing of large distributed datasets') packs Wiggle/bedGraph data into an in... |
| [`biopax/`](formats/biopax.md) | BioPAX | 2 | BioPAX (Biological Pathway Exchange, 2005–2011) models pathways in OWL/RDF — metabolic, regulatory and signalling; BioPAX L3 is the current level. Paxtools,... |
| [`biosql/`](formats/biosql.md) | BioSQL schema | 1 | BioSQL (2002, a Bio* collaboration) is the standard relational schema for storing sequence records, ontology terms and annotations; every Bio* library ships... |
| [`blast/`](formats/blast.md) | BLAST output | 4 | This folder holds the result side of BLAST+: the NCBI_BlastOutput DTD XML (`BLAST_output.xml`, `other.xml`, `sampleXblast.xml`), a saved HTML report (`BLAST_... |
| [`blastdb/`](formats/blastdb.md) | BLAST database indexes | 4 | makeblastdb/BLAST's binary database index files (`.nhr`, `.nin`, `.nsq`: header, index, sequence-length lookup) and their FASTA source. `UniVec_Core` is the... |
| [`cdao/`](formats/cdao.md) | CDAO | 1 | CDAO (Comparative Data Analysis Ontology) is the RDF/XML vocabulary backing evolutionary analyses in Bio* toolkits and TreeBASE exports; `test.cdao` is a wor... |
| [`cel/`](formats/cel.md) | Affymetrix CEL | 1 | CEL files (Affy, since the 1990s) store per-probe cell intensities: version-3 CELs are plain ASCII, version-4 are binary; Bioconductor's `affy`/`oligo`/`limm... |
| [`cellosaurus/`](formats/cellosaurus.md) | Cellosaurus | 2 | Cellosaurus is the reference cell-line knowledge resource (Bairoch/Swiss-IB, 2018– ); its plain-text record style (`ID`, `AC`, `DT`, `CC `, `RX`) mirrors the... |
| [`chain/`](formats/chain.md) | Chain | 3 | A UCSC chain file stores a series of colinear alignment blocks with gaps allowed, linking two assemblies — the format created by `axtChain` and consumed by `... |
| [`clustal/`](formats/clustal.md) | Clustal alignment | 7 | The Clustal format — consensus/identity line below each block of each alignment ('CLUSTAL W' header, ':'/'.'/' ' identity marks) — was born with the original... |
| [`compass/`](formats/compass.md) | COMPASS | 2 | COMPASS (Sadreyev & Grishin, 2003) compares profile-hidden-Markov models; this folder holds its output profile comparisons used by Biopython's parser. |
| [`cram/`](formats/cram.md) | CRAM | 5 | CRAM is a reference-based, column-oriented compression of alignments, developed at the Sanger / EBI (Markus Fritz, Vadim Zalunin, Chris Saunders) with spec v... |
| [`csv/`](formats/csv.md) | CSV | 5 | Comma-separated values — the universal tabular exchange (RFC 4180) — used here for small experimental result tables from the Python-for-biology course. |
| [`embl/`](formats/embl.md) | EMBL | 6 | The EMBL flat file is the ENA/EMBL-Bank record format: per-line tag prefixes (ID, AC, DT, DE, FT feature table, SQ sequence…). Born with the EMBL Data Librar... |
| [`emboss/`](formats/emboss.md) | EMBOSS reports | 3 | EMBOSS (Rice, Longden & Bleasby, 2000) outputs pairwise alignments from `needle` (Needleman–Wunsch) and `water` (Smith–Waterman) and local similarity tools i... |
| [`entrez/`](formats/entrez.md) | E-utilities XML | 4 | NCBI's Entrez Programming Utilities return structured XML records (einfo database summaries, elink neighbour lists, efetch full records, biosample metadata)... |
| [`fasta/`](formats/fasta.md) | FASTA | 38 | FASTA is the most widely used sequence exchange format in biology: one or more records, each starting with a `>` header line (identifier plus free descriptio... |
| [`fastq/`](formats/fastq.md) | FASTQ | 11 | FASTQ stores a nucleotide sequence together with per-base Phred quality scores in a four-line record (`@` header, sequence, `+` header repeat, qualities). It... |
| [`fssp/`](formats/fssp.md) | FSSP | 1 | FSSP (Families of Structurally Similar Proteins; Holm & Sander, 1993) is the DALI all-against-all protein structure-alignment database's record format: align... |
| [`gck/`](formats/gck.md) | GeneConstructionKit | 1 | .gck is the binary project format of Textco's GeneConstructionKit (1990s), still used for cloning annotations and readable by Biopython. |
| [`gct/`](formats/gct.md) | GCT | 2 | .gct (GeneCluster Text) came out of the Broad Institute/GenePattern ecosystem (Golub/Broad 2003): a two-row-header matrix of expression values (Name, Descrip... |
| [`genbank/`](formats/genbank.md) | GenBank / GenPept | 18 | The GenBank flat file format is NCBI's classic record format: a LOCUS header block, a feature table (source, CDS, gene…), then BASE COUNT and the ORIGIN sequ... |
| [`genepop/`](formats/genepop.md) | GENEPOP | 2 | GENEPOP is the population-genetics input format of Raymond & Rousset's GENEPOP (1995): title, per-locus allele blocks, and individual-genotype lines. Consume... |
| [`gfa/`](formats/gfa.md) | GFA | 3 | GFA (Graphical Fragment Assembly, v1.0 in 2016 by Heng Li et al., v2.0 in 2020) encodes assembly and variation graphs — segments (S), links (L), paths (P/W)... |
| [`gff/`](formats/gff.md) | GFF / GFF3 | 7 | The General Feature Format (GFF) is a 9-column, tab-delimited text format for annotations on a reference sequence: genes, mRNAs, exons, repeats, variants. Or... |
| [`go/`](formats/go.md) | Gene Ontology associations | 3 | GAF is the Gene Ontology consortium's Gene Association Format (2001): two header lines and 17 tab-separated fields per assertion (DB, gene, GO ID, evidence c... |
| [`gtf/`](formats/gtf.md) | GTF | 3 | GTF (Gene Transfer Format) is GFF2 with an Ensembl-defined gene/transcript id convention (`gene_id`, `transcript_id` attributes). Made standard by Ensembl an... |
| [`gwas/`](formats/gwas.md) | GWAS | 2 | The IGV .GWAS format lists genome-wide association results as a simple chromosome-position-p value table so that Manhattan-style tracks can be rendered. |
| [`hhsuite/`](formats/hhsuite.md) | HH-suite reports | 1 | .hhr is the output report of HHblits/HHsearch (Söding 2005; HH-suite, Remmert et al. 2011): a header, a summary table of profile-HMM hits, and per-hit alignm... |
| [`hmmer/`](formats/hmmer.md) | HMMER outputs | 5 | HMMER3 (Eddy lab) emits three textual result styles: the long-form text report, the `--tblout` tabular summary, and the `--domtblout` domain table (used down... |
| [`infernal/`](formats/infernal.md) | Infernal | 3 | Infernal (INFERence of RNA ALignment, Eddy lab, 2002–) searches RNA profiles with covariance models; cmsearch/cmscan emit the same text and tabular (`--tblou... |
| [`intelligenetics/`](formats/intelligenetics.md) | IntelliGenetics / MASE | 1 | IntelliGenetics (IG) is the 1980s commercial sequence package's text format; the MASE extension adds per-line annotation columns to mark secondary structure... |
| [`interproscan/`](formats/interproscan.md) | InterProScan | 1 | InterProScan (EMBL-EBI) annotates protein sequences with domain signatures from Pfam, SMART, PROSITE, etc.; the XML output bundles the per-sequence hits and... |
| [`kegg/`](formats/kegg.md) | KEGG records & KGML | 3 | KEGG flat-file entries (compound, enzyme, gene, reaction) mirror the KEGG REST records of the Kyoto Encyclopedia of Genes and Genomes (Kanehisa & Goto, 2000)... |
| [`maf/`](formats/maf.md) | MAF | 6 | MAF (Multiple Alignment Format) is the UCSC format for multiple alignments — scored blocks of aligned species rows with coordinates per genome, emitted by th... |
| [`matrix10x/`](formats/matrix10x.md) | 10x Genomics Matrix Market | 3 | The 10x CellRanger matrix trio — MatrixMarket `matrix.mtx` plus `barcodes.tsv` and `genes.tsv` — has been the de facto single-cell RNA-seq exchange since Cel... |
| [`mauve/`](formats/mauve.md) | Mauve XMFA | 3 | Extensible Multi-FASTA (XMFA) is the output of progressiveMauve (Darling et al., 2004): locally-collinear blocks (LCBs) of one or more genomes, each with coo... |
| [`mgf/`](formats/mgf.md) | MGF | 2 | MGF (Mascot Generic Format, Matrix Science, late 1990s) is the plain-text peak list: BEGIN IONS/BEGIN_IONS headers with PEPMASS, RTINSECONDS, TITLE metadata... |
| [`mmcif/`](formats/mmcif.md) | mmCIF | 1 | mmCIF (macromolecular CIF, CIF 1.1 dictionaries from the 1990s, PDB archive default since 2014) describes structures and metadata as key-value/tagged data bl... |
| [`mol2/`](formats/mol2.md) | Tripos MOL2 | 2 | Tripos MOL2 (1992) is the Sybyl molecule format: `@<TRIPOS>MOLECULE/ATOM/BOND/…` records with atom types and charges — a common interchange for ligand prepar... |
| [`msf/`](formats/msf.md) | GCG MSF | 2 | MSF (Multiple Sequence/Alignment Format, of the classic Genetics Computer Group Wisconsin Package, 1983–) stores an alignment as an interwoven block table wi... |
| [`msp/`](formats/msp.md) | NIST MSP | 2 | MSP (NIST MS Search, from the NIST/EPA/NIH mass spectral library 1998) encodes spectral libraries as `Name: /Comment:/Num Peaks:` records — the dominant libr... |
| [`mz5/`](formats/mz5.md) | mz5 | 1 | mz5 is an HDF5-based mass-spectrometry data format from the PSI-era 'mz5' working group (2011), a compact binary alternative to mzML supported by ProteoWizard. |
| [`mzidentml/`](formats/mzidentml.md) | mzIdentML | 3 | mzIdentML (mzid, HUPO-PSI, 2011, replacing pepXML as the PSM exchange standard) records peptide-spectrum matches, protein level inference and search settings... |
| [`mzml/`](formats/mzml.md) | mzML | 3 | mzML (HUPO-PSI Proteomics Standards Initiative, 2009, replacing mzXML and netCDF) is the XML exchange format for LC-MS(/MS): spectra encoded as binary base-6... |
| [`mzmlb/`](formats/mzmlb.md) | mzMLb | 1 | mzMLb (2019, Sanderson et al.) wraps mzML spectra in HDF5 for random-access performance on petabyte-scale MS data; an optional PSI-endorsed representation re... |
| [`mztab/`](formats/mztab.md) | mzTab | 3 | mzTab (HUPO-PSI, 2016) is the tab-flavoured results table linking MS identifications and quantifications to external references — MTD metadata lines, PRH/PEP... |
| [`mzxml/`](formats/mzxml.md) | mzXML | 1 | mzXML (Seattle Proteome Center/ISB, 2003, Pedrioli et al.) predates mzML and was the original open LC-MS exchange format; largely superseded, still accepted... |
| [`net/`](formats/net.md) | Net | 1 | The UCSC net format describes a chain alignment at the whole-chromosome/genome level: it nests chains inside 'nets' with coverage statistics, produced by `ch... |
| [`newick/`](formats/newick.md) | Newick | 4 | Newick (the 'New Hampshire' tree format, agreed 1986) writes a rooted or unrooted tree as nested parenthesized node names with branch lengths: `((A:0.1,B:0.2... |
| [`nexml/`](formats/nexml.md) | NeXML | 1 | NeXML (Vos et al., 2012) is the RDF/XML phyloinformatics exchange schema: linked OTUs, characters and phylogenies with metadata — designed as a machine-reada... |
| [`nexus/`](formats/nexus.md) | NEXUS | 3 | NEXUS (Maddison, Swofford & Maddison 1997) is the phylogenetics 'swiss-army' block format: TAXA, CHARACTERS, TREES, PAUP/MRBAYES command blocks, charset/set... |
| [`nib/`](formats/nib.md) | UCSC nib | 2 | .nib is the older UCSC 4-bit-per-base nibble format (Kent, 2002), the direct predecessor of 2bit: fixed-width binary with packed IUPAC letters, big- or littl... |
| [`obo/`](formats/obo.md) | OBO ontologies | 1 | OBO Flat File Format is the ontology syntax (Horrocks/OBOFoundry founders, 2001) used by the Gene Ontology and most OBO Foundry ontologies: stanza headers (`... |
| [`paf/`](formats/paf.md) | PAF | 1 | PAF (Pairwise Mapping Format, Heng Li, 2017) is minimap2's tab-delimited alignment output ('query name, length, start, end, strand, target…, cigar:Z:CG') — t... |
| [`paml/`](formats/paml.md) | PAML control files | 2 | .ctl files configure PAML (Yang, 1997, 2007) codon and nucleotide model analyses (codeml, baseml): sequence file, tree file, model, omega settings. They are... |
| [`pdb/`](formats/pdb.md) | PDB | 3 | The Protein Data Bank format (Bernstein et al., 1972-1977; fixed-column 80-character lines: ATOM, HETATM, CONECT, HEADER/TITLE/REMARK) is the oldest and stil... |
| [`peaks/`](formats/peaks.md) | ENCODE peak formats | 3 | narrowPeak, broadPeak and gappedPeak are the ENCODE project's summit-file formats (from the 2010s TF/dnase pipeline, MACS2/SICER outputs): chrom/start/end, s... |
| [`pepxml/`](formats/pepxml.md) | pepXML | 2 | pepXML (Seattle Proteome Center/ISB, 2005) was the first widely adopted peptide search-result XML — the TPP pipeline's native format, produced by SEQUEST, Co... |
| [`pfm/`](formats/pfm.md) | PFM / JASPAR | 2 | Position frequency matrix files (the JASPAR `.pfm` style since 2004) tabulate, per column, the observed base at each position of a transcription-factor bindi... |
| [`phd/`](formats/phd.md) | PHRED PHD | 4 | PHD ('phd' format) stores per-base nucleotide calls with their Phred quality, peak index and trace information — output of the Phred base caller (Ewing & Gre... |
| [`phylip/`](formats/phylip.md) | PHYLIP | 6 | PHYLIP (Felsenstein, 1989) alignment format stores, for each sequence, a name (truncated to 10 characters in classic sequential style) then the characters; t... |
| [`phyloxml/`](formats/phyloxml.md) | phyloXML | 3 | phyloXML (Han & Zmasek, 2009) is an XML schema for phylogenetic trees where each node can carry annotations (taxonomy, gene names, confidence, geometry) — us... |
| [`pir/`](formats/pir.md) | NBRF/PIR | 3 | PIR (Protein Information Resource / NBRF) is an early sequence database format (1980s, Atlas of Protein Sequence and Structure): `>` (or `>P1;` for aligned)... |
| [`png/`](formats/png.md) | PNG images | 6 | PNG (W3C 1996) lossless raster image — in bioinformatics pipelines it is a standard plot artefact of matplotlib/bokeh/ggplot2 reports. These are bokeh plot e... |
| [`pqr/`](formats/pqr.md) | PQR charges | 1 | .pqr files extend PDB ATOM records with per-atom charge and radius columns (hence P-Q-R) — the input format of APBS/PDB2PQR electrostatics calculations (Bake... |
| [`primer3/`](formats/primer3.md) | Primer3 | 4 | Primer3 (Rozen & Skaletsky, Whitehead, 1996) designs PCR/multiplex/sequencing primers. Its input format is a record of PRIMER_* key-value lines (as in the `t... |
| [`prosite/`](formats/prosite.md) | PROSITE | 4 | PROSITE (Bairoch, 1991) records protein domains, families and functional sites as regular-expression signature patterns (`ps00107.txt` style) with per-entry... |
| [`protxml/`](formats/protxml.md) | protXML | 1 | .prot.xml files store ProteinProphet's protein-level inference — groups, subgroups, proteins, probabilities — complementing pepXML (both from the TPP, Nesviz... |
| [`psl/`](formats/psl.md) | PSL / PSLX | 4 | PSL (Pattern Space Layout) is the output format of Jim Kent's BLAT and of the UCSC pairwise alignment pipeline: 21 tabular fields including block sizes and s... |
| [`qual/`](formats/qual.md) | PHRED quality | 1 | .qual (Ewing & Green 1998) is one Phred quality value in ASCII decimal per line, matched line-for-line to a FASTA counterpart — the pre-FASTQ way to carry ba... |
| [`saf/`](formats/saf.md) | SAF | 1 | SAF (Simple Alignment Format?) is a minimal whitespace-delimited alignment format supported by Biopython's AlignIO and a handful of tools — useful as a quick... |
| [`sam/`](formats/sam.md) | SAM | 3 | SAM (Sequence Alignment/Map) is the tab-delimited text format for alignments of reads to a reference — an optional `@` header section followed by one line pe... |
| [`sbml/`](formats/sbml.md) | SBML | 6 | SBML (Systems Biology Markup Language, 2003; Level 3 core + packages) is XML for biochemical reaction network models — reactants, kinetic rate laws, events —... |
| [`sdf/`](formats/sdf.md) | SDF | 2 | Structure-Data File (SDF, MDL/BASF, 1990s) stores one or more molecules as MOL blocks (V2000/V3000 atom/bond tables) plus a tags/values section; the lingua f... |
| [`seg/`](formats/seg.md) | SEG | 1 | .seg files list copy-number segments per sample for the IGV genome browser (broad/continuous copy number tracks). Common output of GISTIC-style pipelines; th... |
| [`seqxml/`](formats/seqxml.md) | SeqXML | 3 | SeqXML (Schudoma et al., 2012, Bioinformatics) is a lightweight XML equivalent to FASTA: sequence records with organism, description and rich per-record meta... |
| [`sff/`](formats/sff.md) | SFF | 5 | SFF (Standard Flowgram Format) is the Roche/454 sequencer container: per-read flow-order intensities converted on the fly to nucleotide flowgrams with qualit... |
| [`smi/`](formats/smi.md) | SMILES | 2 | SMILES (Simplified Molecular Input Line Entry System, Weininger 1988; Daylight) encodes molecules as plain strings — the most compact chemical identifier tex... |
| [`snapgene/`](formats/snapgene.md) | SnapGene | 2 | .dna files are SnapGene's (GSL Biotech) XML container for plasmid maps, annotated features, primers and enzymes; adopted by many cloning-design tools (Benchl... |
| [`soft/`](formats/soft.md) | GEO SOFT | 5 | SOFT (Simple Omnibus Format in Text) is NCBI GEO's platform/sample/series record format: caret-tagged (`^PLATFORM =`, `!Sample_title =`) attribute lines arra... |
| [`sqlite/`](formats/sqlite.md) | SQLite database | 1 | SQLite is the single-file embedded SQL database (Richard Hipp, 2000). Commonly used in bioinformatics for local sample registries, BioSQL backends, tool cach... |
| [`stockholm/`](formats/stockholm.md) | Stockholm | 4 | Stockholm is the alignment format of the Pfam and Rfam databases and the HMMER3 '--cpu' text MSA: `#=GF`/`#=GC`/`#=GS` annotation lines (Pfam families, refer... |
| [`tdf/`](formats/tdf.md) | TDF | 1 | TDF (Tile Data Format) is IGV's indexed, tiled, summarised coverage format: an igvtools-generated binary tree of window counts allowing fast zooming over hug... |
| [`transfac/`](formats/transfac.md) | TRANSFAC motif | 1 | The TRANSFAC flat-text motif format (BIOBASE, 1990s) is the other classic TF-binding site file style: `P` line with A/C/G/T frequencies. Read by Bio.motifs (... |
| [`tree/`](formats/tree.md) | Clustal dendrograms | 2 | .dnd files are the Newick-style guide trees CLUSTAL writes to steer progressive alignment (and NJPlot exports). BioPython used to call them 'clustal dendrogr... |
| [`twobit/`](formats/twobit.md) | UCSC 2bit | 6 | .2bit is Jim Kent's nibble-packed binary genome format (2003): 4 bases per byte with optional N masking, plus a header table for random access. It underlies... |
| [`txt/`](formats/txt.md) | Plain text records | 4 | A grab-bag of plain-text artifacts used in bioinformatics teaching: a raw nucleotide dump without headers (`.txt`), lists of PCR primers, numbered sequence o... |
| [`uniprot/`](formats/uniprot.md) | UniProt flat file & XML | 11 | UniProtKB's flat-file format (the 'ID AC DT DE FT SQ' pipe record of Swiss-Prot/ TrEMBL) and its UniProt XML mirror describe curated protein entries. Swiss-P... |
| [`vcf/`](formats/vcf.md) | VCF | 16 | The Variant Call Format (VCF) tab-delimitedly describes sequence variants with a header of meta-information, one line per variant (CHROM, POS, ID, REF, ALT,... |
| [`wig/`](formats/wig.md) | Wiggle | 2 | Wiggle (WIG) encodes continuous-value tracks: `fixedStep`/`variableStep` blocks of per-position values introduced with the UCSC genome browser in 2002. Large... |
| [`xdna/`](formats/xdna.md) | xDNA | 2 | .xdna/.xprt are the binary plasmid-map format of Ben Haller's xDNA viewer, supported by Serial Cloner, pLann and now Biopython's SeqIO. |
| [`xlsx/`](formats/xlsx.md) | XLSX | 1 | Office Open XML spreadsheet (Microsoft ECMA-376, 2007) — used here for a small sample experiment metadata workbook, a common way sequencing cores deliver sam... |
