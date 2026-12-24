# BAM

BAM is the BGZF (blocked gzip) compressed binary form of SAM: it keeps every
alignment field of SAM but shrinks the file ~5× and allows fast random access through a
companion index. Introduced together with samtools in 2009, it is the working format for
variant calling, coverage analysis, pile-ups and browsers. The `.bai` (and the newer
`.csi`) index files in this folder are what `samtools view region:1-1000` uses to seek
into the file. Consumers: samtools, sambamba, Picard, GATK, deepTools, IGV, JBrowse.

**Files here (15):**

```text
README.md                                                        10.2 KB
bam1.bam                                                         17.3 KB
bam1_sorted.bam                                                  17.3 KB
bamExample.bam                                                   64.0 KB
colons.bam                                                        0.3 KB
colons.bam.bai                                                    0.4 KB
ex1.bam                                                         121.7 KB
ex1_header.bam                                                  121.8 KB
index.bam.csi                                                     0.1 KB
range.bam                                                        13.0 KB
range.bam.bai                                                     0.4 KB
test_input_1_a.bam                                                0.7 KB
test_input_1_b.bam                                                0.7 KB
test_input_1_c.bam                                                0.7 KB
view.fetch-pairs.bam                                              7.1 KB
```

**Where they come from:** Test alignments from [htslib](https://github.com/samtools/htslib/tree/develop/test) (`colons`, `range`, header-only variant), [samtools](https://github.com/samtools/samtools/tree/develop/test/dat) (`test_input_1_a`…) and [Biopython Tests](https://github.com/biopython/biopython/tree/master/Tests); `bamExample.bam` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** `colons.bam.bai`, `range.bam.bai` are the position index files for their BAM; `index.bam.csi` exemplifies the coordinate-sorted CSI index. Spec: [SAM v1](https://samtools.github.io/hts-specs/SAMv1.pdf), section 4 (The BAM format).

## The format, three layers

A BAM file has three nested layers: BGZF blocks, a BAM header, and BAM
alignment records.

### 1. The BGZF container

The file starts with a gzip header carrying the BGZF extra subfield. These
are the first 18 bytes of `colons.bam`:

```text
00000000: 1f8b 0804 0000 0000 00ff 0600 4243 0200 7300
```

- `1f 8b` is the gzip magic, `08` the deflate method, `04` the FEXTRA flag,
  the next four bytes are mtime 0, `00` is XFL, `ff` is OS.
- `06 00` is XLEN = 6: the length of the extra field.
- `42 43` is subfield ID `BC`, `02 00` is SLEN = 2, and `73 00` is
  BSIZE = 0x0073 = 115. A BGZF block is BSIZE + 1 bytes long, so this block
  is 116 bytes.
- `colons.bam` is 268 bytes: BGZF blocks of 116 and 124 bytes, then the
  28-byte empty EOF block starting `1f 8b 08 04 ... 42 43 02 00 1b 00 ...`.

Every BAM here except `bamExample.bam` ends with that 28-byte EOF block.
`bamExample.bam` is not BGZF at all: it begins with `42 41 4d 01` directly.

### 2. The BAM header

Decompressing the BGZF blocks of `colons.bam` yields 646 bytes beginning:

```text
42 41 4d 01              magic "BAM\1"
91 00 00 00              l_text = 145 bytes of SAM header text
40 53 51 09 ...          "@SQ\tSN:chr1\tLN:1000\n@SQ\tSN:chr1:100..."
06 00 00 00              n_ref = 6
05 00 00 00 63 68 72 31 00  l_name = 5, "chr1\0"
e8 03 00 00              l_ref = 1000
```

After `l_text` bytes of SAM header text comes `n_ref`, then one
`l_name`/name/`l_ref` entry per reference sequence. `colons.bam` has 6
references: `chr1`, `chr1:100`, `chr1:100-200`, `chr2:100-200`, `chr3` and
`chr1,chr3`. The order of these entries defines the numeric `refID` values
used in records.

`ex1.bam` shows that the text header can be empty: its decompressed header
has `l_text = 0` and `n_ref = 2`, with the binary reference list holding
`chr1` (1575) and `chr2` (1584). `ex1_header.bam` holds the same 3270
records and adds `@HD	VN:1.3	SO:coordinate` as header text.

### 3. Alignment records

Each record starts with a 4-byte `block_size` (record length excluding
itself), followed by fixed fields, the read name, CIGAR, sequence, qualities
and aux tags. This is the first record of `test_input_1_a.bam`, 75 bytes in
all:

```text
47 00 00 00              block_size = 71
00 00 00 00              refID = 0 ("insert")
31 00 00 00              pos = 49 (0-based, so SAM POS 50)
05                       l_read_name = 5
1e                       mapq = 30
49 12                    bin = 0x1249 (4681)
01 00                    n_cigar_op = 1
63 00                    flag = 99
0a 00 00 00              l_seq = 10
00 00 00 00              next_refID = 0
4f 00 00 00              next_pos = 79 (SAM PNEXT 80)
1e 00 00 00              tlen = 30
72 30 30 30 00           read name "r000\0"
a0 00 00 00              CIGAR 10M: op code 0 in low 4 bits, length 10 << 4
18 88 14 28 12           SEQ ATTTAGCTAC, 4-bit encoded
20 20 20 20 20 20 20 20 20 20  QUAL: ten bytes 0x20 = Phred 32 ("A")
52 47 5a 63 6f 77 00     aux tag RG:Z:cow, NUL-terminated
50 47 5a 62 75 6c 6c 00  aux tag PG:Z:bull, NUL-terminated
```

The 4-bit sequence alphabet is `=ACMGRSVTWYHKDBN`. A missing base quality is
stored as `0xff`, which renders as `*` in SAM. CIGAR operations are stored
as one 32-bit integer each: `(length << 4) | op`, with op 0 = M, 1 = I,
2 = D, 3 = N, 4 = S, 5 = H, 6 = P, 7 = =, 8 = X.

### What the BAM files here contain

- `bam1.bam` and `bam1_sorted.bam` hold the same 200 records in the same
  order. `bam1.bam` has no `@HD` line; `bam1_sorted.bam` adds `@HD	VN:1.3	SO:coordinate`.
  Only 3 of the 200 reads are mapped (`samtools flagstat` reports
  3 mapped, 196 unmapped from FLAGs 77/141); one read has FLAG 69 and
  coordinates but the unmapped bit set.
- `ex1.bam` and `ex1_header.bam` have 3270 records, 3235 mapped, 35 unmapped,
  and differ only in the `@HD` header text (see above).
- `range.bam` has 112 records on 4 of its 7 `CHROMOSOME_*` references, with
  FLAGs 83, 97, 99, 145, 147, 161 and 163, and tags including `X0:i`, `X1:i`,
  `XA:Z`, `XG:i`, `AM:i`, `SM:i`, `XM:i`, `XO:i`, `XT:A`, `MD:Z`, `NM:i`
  and `RG:Z:1`.
- `colons.bam` has 6 records across 5 of its 6 references (two reads map to
  `chr1`); reference names contain `:` and `,` (`chr1:100`, `chr1:100-200`,
  `chr2:100-200`, `chr1,chr3`), which makes region arguments such as
  `chr1:100-200` ambiguous.
- `test_input_1_a.bam`, `test_input_1_b.bam` and `test_input_1_c.bam` are
  small samtools test files with 15, 12 and 13 records. They exercise
  CIGARs with `I`, `D`, `S`, `H` and `P` (for example `8M4I4M1D3M` and
  `1S2I6M1P1I1P1I4M2I`), the array tag `XX:B:S,12561,2,20,112`, the string
  tag `XA:Z:abc` and differing headers.
- `view.fetch-pairs.bam` has 40 records, 37 mapped, 3 unmapped, and 6
  duplicate-flagged reads (FLAG 1024 plus pairing bits, for example 1107,
  1123, 1171 and 1187). Read names end in `#43`.
- `bamExample.bam` is 64 KiB of uncompressed BAM 1.0 (`BAM\1` at byte 0). Its
  header has `l_text = 28881` and `n_ref = 113`; the file stops without the
  BGZF EOF block, so `samtools view -H` warns that the EOF marker is absent
  and `samtools view` fails while reading records.

### Indexes

`colons.bam.bai` and `range.bam.bai` are BAI files. They start with the
uncompressed magic `42 41 49 01` (`BAI\1`) and hold the binning index used
for region queries. `index.bam.csi` is a CSI file: it is BGZF-compressed and
decompresses to `CSI\1` with `min_shift = 14` and `depth = 2`. It has no
matching `index.bam` companion in this folder. A BAI or CSI index must match
the exact BAM it indexes and is only useful for coordinate-sorted records.

### Things a reader must cope with

- **BGZF is not plain gzip.** It is a series of gzip members with `BC` extra
  subfields; standard gzip tools can decompress the stream, but random access
  needs the BGZF block size and the `.bai`/`.csi` index. The 28-byte empty
  BGZF block marks a complete BAM; its absence is a truncation signal.
- **`bamExample.bam` is raw, not BGZF.** It has no gzip wrapper, no EOF block
  and is cut off at 65,536 bytes. Do not assume every `.bam` is BGZF.
- **POS is 0-based in BAM.** SAM viewers add 1. `test_input_1_a.bam` stores
  `pos = 49` and `samtools view` prints POS 50. `tlen`, `next_pos` and
  `refID` follow the same rules as PNEXT, RNEXT and TLEN in SAM.
- **Reference names come from the binary dictionary.** `ex1.bam` has an
  empty text header (`l_text = 0`) but still decodes `@SQ` lines because the
  reference list is stored separately after the text.
- **Flags decide mapping and pairing.** `bam1.bam` has reads with FLAG 69 and
  coordinates whose unmapped bit is set; flagstat counts only 3 mapped reads
  out of 200. Duplicate reads (FLAG 1024) occur in `view.fetch-pairs.bam`.
- **Headers and sort order can disagree or be missing.** `bam1.bam` is in
  coordinate order but has no `@HD SO:coordinate`; `bam1_sorted.bam` is byte-
  for-byte the same records with that line added. Several tools require the
  `@HD` line for sorted input.
- **Contig names are arbitrary strings.** `colons.bam` deliberately uses
  colons and commas in reference names, so parsers must not split region
  strings naively on `:` or `-`.
- **Optional tags are binary SAM tags.** They use the same `TAG:TYPE:VALUE`
  names as SAM, with `Z` strings and `B` arrays NUL-terminated or length
  prefixed in the binary record, and are not fixed-width columns.

## Sources

- [SAM Format Specification, SAMv1.pdf](https://samtools.github.io/hts-specs/SAMv1.pdf),
  section 4 "The BAM format" and appendix on BGZF: magic, header layout,
  record fields, 4-bit sequence encoding, CIGAR packing, aux tags and the
  BGZF block structure including BSIZE and the EOF block.
- [samtools documentation](https://www.htslib.org/doc/samtools.html):
  `samtools view`, `samtools flagstat`, `samtools index` and region syntax.
- [htslib test data](https://github.com/samtools/htslib/tree/develop/test):
  origin of `colons.bam`, `range.bam` and their indexes.
- [samtools test data](https://github.com/samtools/samtools/tree/develop/test/dat):
  origin of the `test_input_1_*` files.
