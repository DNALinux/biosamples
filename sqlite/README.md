# SQLite database

SQLite is the single-file embedded SQL database (Richard Hipp, 2000). Commonly used
in bioinformatics for local sample registries, BioSQL backends, tool caches (galaxy,
cellranger metadata). The file here is the small sample database used in the book's
Python course.

**Files here (2):**

```text
PythonU.db                                                        8.0 KB
README.md                                                         3.9 KB
```

**Where they come from:** `PythonU.db` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** Format: the [SQLite file format documentation](https://www.sqlite.org/fileformat.html).

## The format, header and pages

An SQLite database is one file divided into fixed-size pages. `PythonU.db` is 8,192
bytes, exactly 2 pages of 4,096 bytes. The first 100 bytes are the database header:

```text
00000000: 5351 4c69 7465 2066 6f72 6d61 7420 3300  SQLite format 3.
00000010: 1000 0101 0040 2020 0000 0002 0000 0002  .....@  ........
00000020: 0000 0000 0000 0000 0000 0001 0000 0004  ................
00000030: 0000 0000 0000 0000 0000 0001 0000 0000  ................
```

| Offset | Bytes | Field | Value here |
|---|---|---|---|
| 0 | 16 | Magic string | `SQLite format 3\0` |
| 16 | 2 | Page size | `0x1000` = 4096 |
| 18, 19 | 1 each | Write and read format versions | 1 and 1 (rollback journal) |
| 20 | 1 | Reserved space per page | 0 |
| 21, 22, 23 | 1 each | Payload fractions | 64, 32, 32 |
| 24 | 4 | File change counter | 2 |
| 28 | 4 | Database size in pages | 2 |
| 32, 36 | 4 each | Freelist trunk page and count | 0 and 0 |
| 40 | 4 | Schema cookie | 1 |
| 44 | 4 | Schema format number | 4 |
| 56 | 4 | Text encoding | 1 = UTF-8 |
| 60 | 4 | User version | 0 |
| 92 | 4 | Version-valid-for number | 2 |
| 96 | 4 | SQLite version number | 3013000 = 3.13.0 |

Page 1 holds the schema table `sqlite_master`. Querying it returns one table, rooted
at page 2:

```text
table  Students  Students  rootpage=2
CREATE TABLE Students(ID int, Name text, LastName char,
DateJoined datetext, OutstandingBalance Boolean)
```

The table has five rows, all readable with the `sqlite3` module:

```text
(1, 'Harry',    'Wilkinson', '2016-02-10', 0)
(2, 'Jonathan', 'Hunt',      '2014-02-16', 0)
(3, 'Harry',    'Hughes',    '2015-03-20', 0)
(4, 'Kayla',    'Allen',     '2016-03-15', 1)
(5, 'Virginia', 'Gonzalez',  '2003-04-02', 0)
```

### Things a reader must cope with

- **Types are names, not constraints.** The declared types are `int`, `text`, `char`,
  `datetext` and `Boolean`. `datetext` is not a SQLite type name; by SQLite's affinity
  rules it contains `text`, so the column has TEXT affinity. `Boolean` has NUMERIC
  affinity. The stored values are integer for ID and OutstandingBalance and text for
  the other three columns in every row here.
- **No schema constraints.** The table has no primary key, no `NOT NULL` and no
  `CHECK`; row identity comes from the hidden rowid, which happens to match ID 1 to 5
  in this file.
- **Rollback journal mode, not WAL.** Header bytes 18 and 19 are both 1, the value for
  the rollback-journal format, and the file size matches two 4,096-byte pages. A WAL
  database uses format version 2 and has the WAL state in separate `-wal` and `-shm`
  files.
- **Binary offsets are big-endian.** Multibyte header integers are stored big-endian
  even on little-endian hosts.
- **A copy is enough.** A single file contains schema and rows; no server, client
  library state or companion file is needed to read this fixture.

## Sources

- [SQLite file format](https://www.sqlite.org/fileformat.html): the 100-byte header,
  page layout, `sqlite_master`, record format and version numbers.
- [SQLite datatypes](https://www.sqlite.org/datatype3.html): column affinity rules and
  the five storage classes.
- [Py4Bio sample files](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  origin of `PythonU.db`.
