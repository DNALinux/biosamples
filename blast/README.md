# BLAST output

This folder holds the result side of BLAST+: the NCBI_BlastOutput DTD XML
(`BLAST_output.xml`, `other.xml`, `sampleXblast.xml`), a saved HTML report
(`BLAST_output.html`) — the format NCBI's web BLAST emails/returns. Parsers: Bio.Blast.NCBI*
(legacy XML, 'D' HTML), bioperl, sra-tools' blast wrappers.

**Files here (5):**

```text
BLAST_output.html                                                15.6 KB
BLAST_output.xml                                                 18.0 KB
README.md                                                         0.9 KB
other.xml                                                       387.2 KB
sampleXblast.xml                                                  7.3 KB
```

**Where they come from:** Seeded entirely from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** `UniVec_Core` in `blastdb/` is the database queried to produce some of these outputs. Specs: NCBI_BlastOutput DTD (shipped with BLAST+).
