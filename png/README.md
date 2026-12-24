# PNG images

PNG (W3C 1996) lossless raster image — in bioinformatics pipelines it is a standard
plot artefact of matplotlib/bokeh/ggplot2 reports. These are bokeh plot exports and small
matplotlib figures from the Python-for-biology course.

**Files here (7):**

```text
README.md                                                         4.6 KB
bokeh_plot (3).png                                               2.56 MB
bokeh_plot (8).png                                              209.6 KB
bokeh_plot (9).png                                              502.4 KB
bokeh_plot.png                                                   43.8 KB
heatmap7.png                                                     78.1 KB
scatter.png                                                      66.6 KB
```

**Where they come from:** Seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** Reference: [PNG specification (ISO/IEC 15948)](https://www.w3.org/TR/PNG/).

## The format, chunks in order

A PNG file starts with the fixed 8-byte signature `89 50 4E 47 0D 0A 1A 0A`, then a
sequence of chunks. Each chunk is a 4-byte big-endian length, a 4-byte type, that many
bytes of data, and a 4-byte CRC over the type and data. The first chunk must be `IHDR`
and the last `IEND`; image data is carried by one or more `IDAT` chunks.

`scatter.png` begins like this:

```text
00000000: 8950 4e47 0d0a 1a0a 0000 000d 4948 4452  .PNG........IHDR
00000010: 0000 0258 0000 0258 0806 0000 00be 6698  ...X...X......f.
00000020: dc00 0020 0049 4441 5478 5eec 9d07 9414  ... .IDATx^.....
```

The bytes decode as: signature; `0000 000d` = length 13; `4948 4452` = `IHDR`; width
`0000 0258` = 600; height `0000 0258` = 600; bit depth `08`; color type `06`
(truecolor with alpha, RGBA); compression method `00`; filter method `00`; interlace
method `00`; CRC `be6698dc`; then length `0000 2000` = 8192 for the first `IDAT`
chunk, whose data starts with the zlib header bytes `78 5e`.

Each `IHDR` has fields in the same order:

| File | Width x height | Bit depth | Color type | `IDAT` chunks | Other chunks |
|---|---|---|---|---|---|
| `bokeh_plot (3).png` | 1200 x 1200 | 8 | 6 (RGBA) | 328 | none |
| `bokeh_plot (8).png` | 600 x 600 | 8 | 6 (RGBA) | 27 | none |
| `bokeh_plot (9).png` | 600 x 600 | 8 | 6 (RGBA) | 63 | none |
| `bokeh_plot.png` | 700 x 600 | 8 | 6 (RGBA) | 6 | none |
| `heatmap7.png` | 601 x 600 | 8 | 2 (RGB) | 10 | `sBIT`, `tEXt` |
| `scatter.png` | 600 x 600 | 8 | 6 (RGBA) | 9 | none |

`heatmap7.png` has two ancillary chunks between `IHDR` and the first `IDAT`: `sBIT`
with three bytes `08 08 08` and a `tEXt` chunk with the key `Software` and value
`gnome-screenshot`. All chunks in all six files pass their CRC checks, and all have
compression method 0, filter method 0 and interlace method 0.

### Things a reader must cope with

- **Multiple `IDAT` chunks.** `bokeh_plot (3).png` splits its compressed image over 328
  `IDAT` chunks, most of them 8,192 bytes; the data is the concatenation of all `IDAT`
  chunk payloads before zlib decompression. Treating the first chunk as the whole image
  fails.
- **Chunk boundaries are not scanlines.** Chunk lengths are storage boundaries chosen
  by the encoder, not image rows. Decompress the concatenated stream and then remove
  the per-row filter byte.
- **Color type changes bytes per pixel.** Color type 6 (RGBA) needs 4 bytes per pixel
  plus one filter byte per row; `heatmap7.png` is color type 2 (RGB), 3 bytes per pixel
  plus the filter byte. Do not reuse the same stride for all files.
- **Ancillary chunks may appear anywhere before `IEND`.** `heatmap7.png` carries `sBIT`
  and `tEXt`; the bokeh exports have only `IHDR`, `IDAT` and `IEND`. Skip unknown
  chunks by length and CRC rather than assuming a fixed sequence.
- **CRCs and lengths are big-endian.** Both the 4-byte lengths and 4-byte CRCs are
  stored most significant byte first, while the signature is a fixed byte sequence.
- **Names contain spaces and parentheses.** `bokeh_plot (3).png`, `bokeh_plot (8).png`
  and `bokeh_plot (9).png` need quoting in shells and URL-encoding in paths.
- **No text metadata in bokeh exports.** Five of the six files have no `tEXt` or `iTXt`
  chunks, so title or axis text cannot be recovered from the file; only `heatmap7.png`
  records its producer.

## Sources

- [PNG specification, W3C Recommendation](https://www.w3.org/TR/png-3/): signature,
  chunk layout, `IHDR`, `IDAT`, `IEND`, ancillary chunks and CRC.
- [ISO/IEC 15948, PNG specification](https://www.w3.org/TR/PNG/): the international
  standard version referenced in the top section.
- [Py4Bio sample files](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  origin of the images.
