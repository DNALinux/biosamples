# GFA

GFA (Graphical Fragment Assembly, v1.0 in 2016 by Heng Li et al., v2.0
in 2020) encodes assembly and variation graphs — segments (S), links (L), paths (P/W)
and their overlaps — as a plain text graph. Native format of miniasm, hifiasm, gfatools,
vg and GBZ tools; parsed by Biopython's experimental GFA reader.

**Files here (4):**

```text
README.md                                                         5.5 KB
fake_gfa2.gfa                                                     0.0 KB
seq.gfa                                                          17.8 KB
seq_with_len.gfa                                                 14.9 KB
```

**Where they come from:** `seq.gfa`, `seq_with_len.gfa` (GFA1 variants) and `fake_gfa2.gfa` (GFA2 style) from [Biopython Tests/GFA](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Spec: the [GFA1/GFA2 specifications](https://github.com/GFA-spec/GFA-spec) maintained by the authors of the format.

## The format, line by line

GFA1 is tab-delimited text. Each line starts with a record type: `H` header, `S` segment,
`L` link, `C` containment, `P` path, `W` walk (and `J` jump since v1.2). Optional fields
after the required columns are `TAG:TYPE:VALUE`. None of the files here has an `H`, `P`
or `W` line: `seq.gfa` contains 8 `S` lines and 11 `L` lines, and `seq_with_len.gfa`
contains 9 `S` lines and 12 `L` lines.

An `S` line in GFA1 is `S <name> <sequence> [tags]`. The sequences here are long single
lines; this is the first segment of `seq.gfa` with the sequence shortened for display:

```text
S	MTh0	GATCACAGGTCTATCACCCT...	SN:Z:MT_human	SO:i:0	SR:i:0
```

The segment is named `MTh0`, its sequence column is 4001 bases long, and the three
optional tags are `SN:Z:MT_human` (string), `SO:i:0` (integer) and `SR:i:0` (integer).
`seq.gfa` has 8 segments from 501 to 5003 bases and tags of the same three kinds.
GFA1.md defines `LN` (length), `RC` (read count), `FC`, `KC`, `SH` and `UR`; `SN`, `SO`
and `SR` are extra tags using the standard three-part syntax.

The second file, `seq_with_len.gfa`, uses `LN:i` and `RC:i` tags. Its first segment is
named `232`, has a 528-base sequence and tags `LN:i:528` and `RC:i:51170`:

```text
S	232	CCTTATACGAAGCCCAGGTTAATCCTGGG...	LN:i:528	RC:i:51170
```

Here the `LN` value equals the actual sequence length (528), so the length is redundant
but present.

An `L` line is `L <from> <fromOrient> <to> <toOrient> <overlap> [tags]`. The orientation
is `+` or `-` (for `-`, the segment is reverse-complemented), and the overlap column is
a CIGAR string or `*`. The first link and a self-link from `seq.gfa`:

```text
L	MTh0	+	MTh4001	+	0M	SR:i:0
L	MTh4001	+	MTh4001	+	0M	SR:i:1
```

All 11 links in `seq.gfa` have overlap `0M` (adjacent, no overlap) and an `SR:i` tag;
the second line above is a self-link from `MTh4001` to itself. Orientations vary, for
example `MTh0 +` to `MTo3426 -` and `MTo3426 -` to `MTh4502 +`. In `seq_with_len.gfa`
every link has overlap `81M`, and the links do not carry tags:

```text
L	6	+	277	-	81M
L	232	+	277	+	81M
L	333	-	232	+	81M
```

`fake_gfa2.gfa` is a different dialect, GFA2. Its entire content is one GFA2 segment
line:

```text
S	fake	3	AAA
```

In GFA2 the `S` required fields are `S <id> <length> <sequence>` (length before
sequence), so this line names a segment `fake` with length 3 and sequence `AAA`. GFA2
also defines `E` edges, `G` gaps, `F` fragments and `O`/`U` groups instead of GFA1's
`L` links and `P` paths. It has no `H` header line, so the `H VN:Z:2.0` header that
GFA2 allows is absent here.

### Things a reader must cope with

- **The `S` line differs between GFA1 and GFA2.** `S fake 3 AAA` is a valid GFA2
  segment (id, length, sequence), but under GFA1 rules it would read as segment `fake`
  with sequence `3` and tag `AAA`, which is invalid. Without an `H` line, the version
  and field count have to be identified from the file context.
- **No header lines in these files.** Both GFA1 files start directly with `S`, and
  `fake_gfa2.gfa` has no `H` line at all; do not require an `H VN:` line before
  accepting a file.
- **Overlap strings differ.** `seq.gfa` uses `0M` everywhere, meaning adjacent
  segments with no overlap; `seq_with_len.gfa` uses `81M` everywhere. A link can also
  use `*` for an unspecified overlap.
- **Self-links and reverse orientations are legal.** `L MTh4001 + MTh4001 + 0M SR:i:1`
  links a segment to itself, and links such as `MTh0 + MTo3426 -` reverse-complement
  the target.
- **Sequences are not wrapped.** Every `S` line in these files carries its full sequence
  on one tab-separated line (from 89 to 5003 bases). There are no `P` or `W` path lines
  here, so these files show only the segment and link layer of the graph.
- **Tags are typed.** `LN:i:528` and `SO:i:0` are integers; `SN:Z:MT_human` is a
  string. The GFA1 spec defines `A`, `i`, `f`, `Z`, `J`, `H` and `B` tag types and says
  lowercase tags are reserved for users; all tags in these files are `i` or `Z`.

## Sources

- [GFA1 specification, GFA-spec/GFA1.md](https://github.com/GFA-spec/GFA-spec/blob/master/GFA1.md):
  line types, required fields for `S` and `L`, orientations, overlap CIGAR, and the
  optional tag table with `LN` and `RC`.
- [GFA2 specification, GFA-spec/GFA2.md](https://github.com/GFA-spec/GFA-spec/blob/master/GFA2.md):
  the GFA2 grammar, including `S <sid> <slen> <sequence>`, `E` edges and `O`/`U` groups.
- [GFA-spec repository](https://github.com/GFA-spec/GFA-spec): the two specification
  documents.
- The sample files in this folder (`seq.gfa`, `seq_with_len.gfa`, `fake_gfa2.gfa`) are
  the excerpts quoted above.
