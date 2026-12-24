# Net

The UCSC net format describes a chain alignment at the whole-chromosome/genome level:
it nests chains inside 'nets' with coverage statistics, produced by `chainNet` from
`.chain` inputs. It is the backbone over which AXT pairwise alignments are emitted
(`netToAxt`). This file is the entire hg38→panTro6 alignment.

**Files here (2):**

```text
README.md                                                         6.3 KB
hg38.panTro6.net.gz                                             26.03 MB
```

**Where they come from:** `hg38.panTro6.net.gz` from [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/goldenPath/hg38/vsPanTro6/).

**Reference files:** The matching AXT file is in `axt/`; chain counterparts from Biopython tests are in `chain/`. Spec: [net format](https://genome.ucsc.edu/goldenPath/help/net.html).

## The format, line by line

`hg38.panTro6.net.gz` is plain gzip (not BGZF). Decompressed, it has 358
`net` sections, 43,550 `fill` lines and 2,327,759 `gap` lines, with
indentation up to 13 spaces deep. Each target sequence starts with a `net`
line giving its name and length:

```text
net chr1 248956422
```

The following lines are indented by one space per nesting level. A `fill`
is an aligned region belonging to a chain; a `gap` is a target region not
covered by the parent alignment, which may itself contain nested `fill`
lines. The first lines of the file are:

```text
net chr1 248956422
 fill 10917 117 chrUn_NW_019934090v1 - 35629 108 id 7088 score 9224 ali 108 qDup 108 type top tN 0 qN 0 tR 117 qR 108 tTrf 80 qTrf 0
  gap 10941 6 chrUn_NW_019934090v1 - 35713 0 tN 0 qN 0 tR 6 qR 0 tTrf 6 qTrf 0
```

Both `fill` and `gap` lines start with seven fixed fields:

| Field | Example (fill) | Meaning |
|---|---|---|
| class | `fill` | `fill` or `gap` |
| tStart | `10917` | start in the target, 0-based |
| tSize | `117` | size on the target |
| qName | `chrUn_NW_019934090v1` | query sequence name |
| qStrand | `-` | relative orientation |
| qStart | `35629` | start in the query, forward-strand coordinate |
| qSize | `108` | size on the query |

Target coordinates are 0-based half-open: the top-level fill above covers
target positions 10,917 to 11,034, and the next top-level fill starts at
11,034 with size 29,698. The `gap` at 10,941 with size 6 lies inside that
fill. Query `qStart` and `qSize` are given in forward-strand coordinates
even when `qStrand` is `-`; the strand field records orientation, not a
coordinate reversal. This differs from chain files, where minus-strand query
coordinates are reverse-complement coordinates.

After the seven fixed fields come optional `name value` pairs. The common
ones are `id` (chain ID), `score`, `ali` (aligned bases), `qDup` (query
bases used twice or more), `type` (`top`, `syn`, `inv` or `nonSyn`) and the
repeat/N counts `tN`, `qN`, `tR`, `qR`, `tTrf` and `qTrf`. Nested fills can
also carry `qOver` and `qFar`. This deeper excerpt from the same file shows
a non-synonymous nested fill, a gap inside it, and a nested fill with
`qOver` and `qFar`:

```text
   fill 83966 74 chrUn_NW_019934139v1 - 10230 79 id 26422 score 5993 ali 74 qDup 0 type nonSyn tN 0 qN 0 tR 74 qR 79 tTrf 74 qTrf 75
    gap 135496 32 chr1 - 197710152 0 tN 0 qN 0 tR 0 qR 0 tTrf 0 qTrf 0
       fill 1652062 96 chr1 + 347369 45 id 1184007 score 2668 ali 45 qOver 0 qFar 228 qDup 45 type syn tN 0 qN 0 tR 80 qR 0 tTrf 96 qTrf 45
```

### What the file contains

The file is the hg38 target against panTro6 query. Across all 43,550 `fill`
lines, 2,927 are typed `top`, 23,150 `syn`, 4,800 `inv` and 12,673
`nonSyn`; 29,207 have query strand `+` and 14,343 have `-`. The `qOver` and
`qFar` fields appear on 27,950 fill lines. The 358 `net` sections include
main chromosomes such as `chr1` and many `chrUn_*` scaffolds; the final
section is `net chrUn_KI270528v1 2983`. There is no sequence text in a net
file; it describes the alignment layout from which AXT alignments can be
generated.

### Things a reader must cope with

- **Indentation is part of the data.** Child records are indented one space
  from their parent, up to 13 levels deep in this file. Flattening the file
  or splitting on whitespace without counting leading spaces loses the
  parent/child structure.
- **Net and chain treat minus-strand query coordinates differently.** Here
  `qStart` and `qSize` remain forward-strand coordinates while `qStrand`
  says whether the alignment is inverted. In a chain file, minus-strand
  `qStart`/`qEnd` must be subtracted from `qSize`.
- **`fill` and `gap` are different records.** A `fill` carries chain
  information (`id`, `score`, `ali`, `type`); a `gap` usually carries only
  the fixed fields plus `tN qN tR qR tTrf qTrf` and can contain nested
  fills. Do not treat a gap line as an alignment.
- **Optional pairs vary in number and order.** The top-level fill in the
  first example has no `qOver`/`qFar`, while the nested fill does; gap lines
  have no `id` or `type`. Parse the seven fixed fields and then read
  `key value` pairs; do not index by fixed column numbers.
- **The target is single-coverage but the query is not.** `qDup` records
  query bases used more than once, so a query position can appear in
  several fills at different nesting levels.
- **Gzip, not BGZF, and very large.** The compressed file is 26.03 MB but
  expands to over 2.3 million lines. Streaming line-by-line processing is
  needed, and random access requires an external index or a separate
  per-region extraction.

## Sources

- [UCSC net format](https://genome.ucsc.edu/goldenPath/help/net.html):
  `net`, `fill` and `gap` record fields, the indentation rule, the
  `type`/`qDup`/`qOver`/`qFar`/`tN`/`qN`/`tR`/`qR`/`tTrf`/`qTrf`
  definitions and the requirement that indentation encodes hierarchy.
- [UCSC chainNet source, chainNet.c](https://github.com/ucscGenomeBrowser/kent/blob/master/src/hg/mouseStuff/chainNet/chainNet.c):
  the writer that prints the seven fixed fields and converts minus-strand
  chain coordinates into forward query coordinates; its `fill` and `gap`
  comments state that the other-coordinate ranges are always plus strand.
- [UCSC hgdownload hg38 vsPanTro6](https://hgdownload.soe.ucsc.edu/goldenPath/hg38/vsPanTro6/):
  upstream directory for `hg38.panTro6.net.gz`.
- [UCSC wiki: Chains Nets](https://genomewiki.ucsc.edu/index.php/Chains_Nets):
  how nets are built as a hierarchy of chains with gap fillers and how
  single-coverage on the target is defined.
