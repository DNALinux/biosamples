# UniProt flat file & XML

UniProtKB's flat-file format (the 'ID AC DT DE FT SQ' pipe record of Swiss-Prot/
TrEMBL) and its UniProt XML mirror describe curated protein entries. Swiss-Prot started in
1986 (Bairoch, Geneva); today UniProt is the reference protein database consumed by virtually
every annotation pipeline. Parsers: Bio.UniProt, BioPerl, the ebi/ebi-j parsers.

**Files here (12):**

```text
B1IXL9.txt                                                        3.8 KB
F2CXE6.txt                                                        3.3 KB
F2CXE6.xml                                                        6.3 KB
H2CNN8.txt                                                        2.1 KB
H2CNN8.xml                                                        3.7 KB
O23729.txt                                                        3.6 KB
P04439.txt                                                      150.9 KB
P60137.txt                                                        5.0 KB
Q9JJE1.xml                                                        6.4 KB
README.md                                                         1.8 KB
spfile.txt                                                        3.8 KB
uniprotrecord.xml                                                 1.4 KB
```

**Where they come from:** `B1IXL9.txt`, `spfile.txt`, `Q9JJE1.xml`, `uniprotrecord.xml` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); Swiss-Prot txt/xml entries (O23729, P04439, F2CXE6, H2CNN8, P60137) from [Biopython Tests/SwissProt](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** `F2CXE6.xml`/`H2CNN8.xml` are the XML twins of same-ID flat files — useful to compare the two representations. Format: [UniProtKB flat-file doc](https://web.expasy.org/docs/userman.html) and [UniProtXSD](https://www.uniprot.org/).
