# AutoSQL

.as files declare, in a small SQL-like language written by Jim Kent, the EXTRA
columns of a BigBed/BigWig track — the schema that lets `bigBedInfo`/`bigBedToBed` and the
browsers know what a `bigGenePred` or `narrowPeak` record means. They ship alongside
bigBed data on the UCSC genome browser.

**Files here (4):**

```text
README.md                                                         0.9 KB
bed12.as                                                          0.8 KB
bed3.as                                                           0.2 KB
bigPsl.as                                                         2.0 KB
```

**Where they come from:** `bed12.as`, `bed3.as`, `bigPsl.as` from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** These are themselves the reference schemas used with the bigBed files in `bigbed/` (the `bigPsl.bb` file there uses `bigPsl.as` here). Language: UCSC autoSQL docs.
