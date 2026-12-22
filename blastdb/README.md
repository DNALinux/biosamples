# BLAST database indexes

makeblastdb/BLAST's binary database index files (`.nhr`, `.nin`, `.nsq`: header,
index, sequence-length lookup) and their FASTA source. `UniVec_Core` is the subset of
NCBI's UniVec vector-contamination database that ships with the primer-detection pipeline;
search tools such as blastn, BLAST's web interface and contamination checkers (e.g.
NCBI's vecscreen) use these index blocks directly.

**Files here (5):**

```text
README.md                                                         1.0 KB
UniVec_Core                                                     725.9 KB
UniVec_Core.nhr                                                 364.6 KB
UniVec_Core.nin                                                  33.1 KB
UniVec_Core.nsq                                                 133.8 KB
```

**Where they come from:** `UniVec_Core` + `.nhr/.nin/.nsq` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples) (originally from NCBI UniVec).

**Reference files:** `UniVec_Core` is the FASTA that `makeblastdb` built these indexes from. Format: the BLAST database docs shipped with BLAST+ (`README.bdb`).
