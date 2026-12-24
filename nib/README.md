# UCSC nib

.nib is the older UCSC 4-bit-per-base nibble format (Kent, 2002), the direct
predecessor of 2bit: fixed-width binary with packed IUPAC letters, big- or little-endian.
Superseded everywhere but still readable by old kent tools.

**Files here (3):**

```text
README.md                                                         0.7 KB
test_even_bigendian.nib                                           0.0 KB
test_even_littleendian.nib                                        0.0 KB
```

**Where they come from:** Big- and little-endian files plus their FASTA twin from [Biopython Tests/Nib](https://github.com/biopython/biopython/tree/master/Tests/Nib).

**Reference files:** `fasta/test_even.fa` is the FASTA twin; format in kent source `nib.c`.
