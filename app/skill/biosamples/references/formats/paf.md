# PAF

PAF (Pairwise Mapping Format, Heng Li, 2017) is minimap2's tab-delimited alignment
output ('query name, length, start, end, strand, target…, cigar:Z:CG') — the lightweight
interchange for long-read genome/assembly alignments, consumed by miniasm, paftools,
quast, ragtag and pyfaidx-style tools.

**Files here (2):**

```text
README.md                                                         5.5 KB
sample.paf                                                       37.1 KB
```

**Where they come from:** `sample.paf` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Spec: the [PAF format section](https://github.com/lh3/minimap2#paf) of the minimap2 README.

## The format, field by field

PAF is plain text with no header: each line is one alignment, 12 tab-separated
mandatory columns followed by optional SAM-like `TAG:TYPE:VALUE` fields. The
first line of `sample.paf` has 21 columns: 12 fixed fields and 9 tags. Its
`cg:Z` CIGAR is 308 characters long; only its prefix is shown here.

```text
utg000006l	6419	5378	6265	-	1	9981	7572	8474	707	952	2	NM:i:245	ms:i:392	AS:i:392	nn:i:0	tp:A:P	cm:i:3	s1:i:42	s2:i:0	cg:Z:10M2D5M2I3M1I9M4I3M2I5M1D4M4D40M1I13M1D2M5D12M1D2M2I8M9I22M1I31M...
```

| Col | Value | Meaning |
|---|---|---|
| 1 | `utg000006l` | query sequence name |
| 2 | `6419` | query length |
| 3 | `5378` | query start, 0-based, included |
| 4 | `6265` | query end, 0-based, excluded |
| 5 | `-` | relative strand of query to target |
| 6 | `1` | target sequence name |
| 7 | `9981` | target length |
| 8 | `7572` | target start, 0-based, on original strand |
| 9 | `8474` | target end, 0-based, on original strand |
| 10 | `707` | number of residue matches |
| 11 | `952` | alignment block length |
| 12 | `2` | mapping quality (0 to 255; 255 means missing) |

Coordinates are 0-based half-open on both query and target. The strand
column describes the relative orientation of query and target; it does not
change the coordinate system. For this record on the `-` strand, the query
span is `6265 - 5378 = 887` and the target span is `8474 - 7572 = 902`.

The nine tags in `sample.paf` are the same on all six lines, in the same
order: `NM:i` (edit distance), `ms:i` (DP matching score), `AS:i` (alignment
score), `nn:i` (ambiguous bases), `tp:A` (alignment type; `P` here means
primary), `cm:i` (minimizer count), `s1:i` and `s2:i` (minimizer scores),
and `cg:Z` (CIGAR). The CIGAR uses only `M`, `I` and `D` here; it is the
minimap2 CIGAR carried in an optional tag, not SAM's mandatory column 6.

The numbers in the table agree with the CIGAR. For the first record,
`10M2D...` gives 837 `M` bases, 50 `I` bases and 65 `D` bases:

- query span = `837 + 50 = 887`, equal to `6265 - 5378`;
- target span = `837 + 65 = 902`, equal to `8474 - 7572`;
- alignment block length = `837 + 50 + 65 = 952`;
- `837 - 707 = 130` mismatches inside the `M` blocks, and
  `130 + 50 + 65 = 245`, equal to `NM:i:245`.

The same arithmetic holds for the second record: 109,173 `M`, 3,868 `I` and
9,708 `D` give 102,873 matches, block length 122,749 and edit distance
19,876.

### The file here

`sample.paf` has 6 records on 21 columns, all with the same 9 tags. The
query names are `utg000006l`, `utg000013l` and `utg000017c`; target names
are `1`, `KU215903`, `126` and `4009`. Two records are on the `+` strand
and four on the `-` strand. Five records have mapping quality 60; the first
has mapping quality 2. The second `utg000013l` record covers query
0 to 113,041 against `KU215903` 5,168 to 124,049 on the `+` strand, and its
CIGAR is 34,190 characters long.

### Things a reader must cope with

- **No header and variable columns.** The 12 mandatory columns are fixed,
  but optional tags can be absent or differ between records. This file has
  21 fields on every line because all 6 records carry the same 9 tags; a
  general PAF parser must treat columns 13 onward as tag pairs, not fixed
  columns.
- **Optional `cg:Z` may be missing in other PAFs.** minimap2 emits `cg:Z`
  only when asked for base-level CIGAR (for example with `-c`). All six
  records here have it, and two are very long (the second is 34,190
  characters), so line-based tools must allow long lines.
- **Coordinates are 0-based and strand-relative.** Query and target starts
  and ends are on the original sequences; the strand column is orientation
  only. `M` includes mismatches, so column 10 is matches, not `M`.
- **Mapping quality is 0 to 255.** 255 is the missing value; the values here
  are 2 and 60. `NM:i` is not the same as `ms:i` or `AS:i`; `NM` counts
  mismatches plus insertions and deletions, while `ms` and `AS` are scores.
- **No sequence or quality is stored.** PAF is an alignment-coordinate
  interchange, so a consumer that needs bases must fetch them from the query
  and target FASTA using these coordinates.

## Sources

- [PAF: a Pairwise mApping Format](https://github.com/lh3/miniasm/blob/master/PAF.md):
  the 12 mandatory columns, their types, 0-based coordinates and the
  statement that optional SAM-like typed tag pairs may follow.
- [minimap2 README](https://github.com/lh3/minimap2#readme): the `-c` option
  that adds the `cg:Z` CIGAR tag to PAF and the link to the PAF format
  description.
- [minimap2 format.c](https://github.com/lh3/minimap2/blob/master/format.c):
  the emitter that writes `NM:i`, `ms:i`, `AS:i`, `nn:i`, `tp:A`, `cm:i`,
  `s1:i`, `s2:i` and `cg:Z` in this order for PAF records.
- [IGV test data](https://github.com/igvteam/igv/tree/main/test/data):
  upstream location of `sample.paf`.
