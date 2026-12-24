# SnapGene

.dna files are SnapGene's (GSL Biotech) XML container for plasmid maps, annotated
features, primers and enzymes; adopted by many cloning-design tools (Benchling, ApE,
pLann, Geneious, Biopython) as their exchange format.

**Files here (3):**

```text
README.md                                                         7.7 KB
pFA-KanMX4.dna                                                   29.0 KB
sample-d.dna                                                     15.4 KB
```

**Where they come from:** `pFA-KanMX4.dna`, `sample-d.dna` from [Biopython Tests/SnapGene](https://github.com/biopython/biopython/tree/master/Tests/SnapGene).

**Reference files:** Format reference: Biopython SnapGene parser docs (the format was reverse-engineered there).

## The format, packet by packet

A SnapGene `.dna` file is binary, not plain XML: it is a sequence of
packets, each with a 1-byte type, a 4-byte big-endian length, and that many
bytes of payload. The first packet is always a cookie. These are the first
32 bytes of `pFA-KanMX4.dna`:

```text
00000000: 0900 0000 0e53 6e61 7047 656e 6500 0100  .....SnapGene...
00000010: 0d00 0b00 0000 0f66 1f47 4141 4347 4347  .......f.GAACGCG
```

- Offset 0: type `0x09`. Offsets 1 to 4: length `00 00 00 0e` = 14.
- Offsets 5 to 18: the payload `SnapGene` followed by three 16-bit
  big-endian values `0x0001`, `0x000d` and `0x000b` (1, 13, 11). In
  `sample-d.dna` those two version values are 14 and 16 instead.
- Offset 19: type `0x00`. Offsets 20 to 23: length `00 00 0f 66` = 3942.
- Offset 24: the payload's first byte `0x1f`; offset 25 starts the DNA
  sequence `GAACGCGG...`. The sequence packet is one flag byte followed by
  ASCII DNA; its length includes the flag byte. Bit 0 of the flag is the
  topology: `pFA-KanMX4.dna` has `0x1f` (bit set, circular), while
  `sample-d.dna` has `0x02` (bit clear, linear).

The files contain these packets:

| Type | Content | `pFA-KanMX4.dna` | `sample-d.dna` |
|---|---|---|---|
| `0x09` | cookie `SnapGene` + 3 uint16 | 14 | 14 |
| `0x00` | 1 flag byte + DNA sequence | 3942 (3941 bp) | 1001 (1000 bp) |
| `0x02` | binary data, not decoded here | 9421 | 3539 |
| `0x03` | enzyme list with recognition sites | 9828 | 8112 |
| `0x05` | `<Primers>` XML | 169 | 217 |
| `0x06` | `<Notes>` XML | 976 | 468 |
| `0x08` | `<AdditionalSequenceProperties>` XML | 289 | 263 |
| `0x0a` | `<Features>` XML | 4716 | 1574 |
| `0x0d` | binary settings with `Unique 6+ Cutters` | 345 | 345 |
| `0x0e` | `<CustomEnzymeSets/>` XML | - | 41 |
| `0x11` | `<AlignableSequences .../>` XML | - | 45 |
| `0x1c` | `<EnzymeVisibilities vals=""/>` XML | - | 51 |

The numbers in the two right columns are payload lengths in bytes. The
`0x02` packet is a binary block that Biopython's parser does not decode;
the `0x03` payload contains comma-separated recognition sites such as
`GACNNNNNNGTC` and `CCAGGCCTGG`; the `0x0d` payload contains text labels
including `Unique 6+ Cutters`, but is mostly binary.

The `0x06` Notes packet is XML with one field per element. This is the
start of the Notes packet in `pFA-KanMX4.dna`:

```xml
<Notes>
<UUID>4bdbcd8e-3a32-4599-8c39-f269dcd552dc</UUID>
<Type>Synthetic</Type>
<ConfirmedExperimentally>0</ConfirmedExperimentally>
<CustomMapLabel>pFA6-kanMX4</CustomMapLabel>
<UseCustomMapLabel>1</UseCustomMapLabel>
<Description>&lt;html>&lt;body>Plasmid carrying the &lt;i>kanMX&lt;/i> selector module conferring kanamycin resistance. Also known as pFA6a-kanMX4.&lt;/body>&lt;/html></Description>
<Created>2012.5.26</Created>
<LastModified>2020.7.30</LastModified>
<Organism>Saccharomyces cerevisiae</Organism>
```

The `<Type>` is `Synthetic`, and the organism is `Saccharomyces cerevisiae`.
In `sample-d.dna` the Notes packet instead has `<Type>Natural</Type>`,
`<Description>` and `<Comments>` with `Sample Sequence D`,
`<Created UTC="12:1:19">2019.8.3</Created>`,
`<LastModified UTC="9:36:44">2021.7.7</LastModified>` and
`<CreatedBy>Damien Goutte-Gattat</CreatedBy>`. The HTML in `Description`
is XML-escaped (`&lt;html>`, `&lt;body>`), so it is text after XML decoding.

The `0x0a` Features packet is also XML. The start of `pFA-KanMX4.dna` is:

```xml
<?xml version="1.0"?><Features nextValidID="9"><Feature recentID="8" name="SP6 promoter" directionality="1" type="promoter" allowSegmentOverlaps="0" consecutiveTranslationNumbering="1"><Segment range="3925-2" color="#ffffff" type="standard"/><Q name="note"><V text="&lt;html&gt;&lt;body&gt;promoter for bacteriophage SP6 RNA polymerase&lt;/body&gt;&lt;/html&gt;"/></Q></Feature>
```

The file has 9 `<Feature>` elements: `SP6 promoter`, `T7 promoter`, `AmpR
promoter`, `TEF terminator`, `TEF promoter`, `ori`, `KanR` (`CDS`, 459-1268),
`AmpR` (`CDS`, two segments 2614-3405 and 3406-3474) and `kanMX` (`gene`).
`sample-d.dna` has 4 features: `FeatureB` (`misc_binding`, 500-700),
`FeatureA` (`promoter`, 50-150), `FeatureC` (`misc_feature`, 701-720) and
`FeatureD` (`misc_feature`, 721-740). Both files have zero `<Primer>`
elements in their `0x05` packet; the packet still carries
`<HybridizationParams>` attributes such as `minContinuousMatchLen="10"`.

Feature coordinates are 1-based. Each feature has one or more `<Segment>`
elements with a `range` attribute. A range can wrap around the origin of a
circular plasmid, as `3925-2` does for the SP6 promoter in a 3941 bp
sequence. `directionality="1"` is forward and `"2"` is reverse. Qualifiers
are `<Q name="...">` elements holding `<V text="...">` or `<V int="...">`
values.

### Things a reader must cope with

- **Binary framing around XML.** Only some packets are XML; the framing is
  a 1-byte type and a 4-byte big-endian length. Walk packets by type and
  length, skipping types you do not know. Never scan the whole file as
  text.
- **Unknown packet types.** Biopython's parser handles only `0x00`,
  `0x05`, `0x06` and `0x0a`. These files also contain `0x02`, `0x03`,
  `0x08`, `0x0d`, `0x0e`, `0x11` and `0x1c`, which the parser skips.
  Packet order differs between the two files.
- **Version numbers vary.** The cookie has two version values after
  `SnapGene`: 13 and 11 in `pFA-KanMX4.dna`, 14 and 16 in
  `sample-d.dna`. Check the `SnapGene` magic, not exact version numbers.
- **Topology and wrapping ranges.** The DNA packet's flag byte can hold
  more than one bit (`0x1f` in `pFA-KanMX4.dna`, `0x02` in
  `sample-d.dna`); bit 0 controls circular versus linear. On a circular
  sequence, a feature segment can start after it ends (`3925-2`), meaning
  it wraps from near the end back to the beginning.
- **Multiple segments and joined features.** `AmpR` has two adjacent
  segments (`2614-3405`, `3406-3474`) that form one feature. Split a
  feature's location only on the segment boundaries, and join segments in
  order.
- **Escaped HTML in annotations.** Notes, feature notes and qualifier
  values store HTML as escaped text inside XML; after XML parsing the
  strings contain `<html><body>...`. Biopython strips those tags when
  exposing qualifiers.
- **Coordinates are 1-based.** Both raw segment ranges and primer binding
  sites use 1-based coordinates; convert to 0-based when using libraries
  that expect it. Primer binding sites use `boundStrand`, while features
  use `directionality`.
- **One sequence per file.** Both files have exactly one `0x00` sequence
  packet; a second one would be an error for a single-record reader.

## Sources

- [Biopython `Bio.SeqIO.SnapGeneIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.SnapGeneIO.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/SeqIO/SnapGeneIO.py):
  packet framing, the cookie check, the DNA flag byte, and parsing of the
  `0x05`, `0x06` and `0x0a` XML packets.
- [Biopython Tests/SnapGene](https://github.com/biopython/biopython/tree/master/Tests/SnapGene):
  the two files documented here.
- [SnapGene](https://www.snapgene.com/): the software and file format
  producer.
