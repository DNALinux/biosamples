# BioSQL schema

BioSQL (2002, a Bio* collaboration) is the standard relational schema for storing
sequence records, ontology terms and annotations; every Bio* library ships drivers for
it. `biosqldb-sqlite.sql` is the SQLite DDL instantiation.

**Files here (2):**

```text
README.md                                                         6.3 KB
biosqldb-sqlite.sql                                              14.1 KB
```

**Where they come from:** `biosqldb-sqlite.sql` from [Biopython Tests/BioSQL](https://github.com/biopython/biopython/tree/master/Tests/BioSQL).

**Reference files:** Spec: [biosql.org](https://biosql.org/) schema documentation (mysql and postgres DDLs also exist).

## The format, table by table

`biosqldb-sqlite.sql` is a plain SQL script meant to be piped into SQLite. It
contains 28 `CREATE TABLE` statements and 37 `CREATE INDEX` statements, with no
views or triggers. The opening comments are the LGPL notice and a note about
SQLite primary keys. The tables fall into these groups:

| Group | Tables | Purpose |
|---|---|---|
| Databases and entries | `biodatabase`, `bioentry`, `biosequence` | One row per database, per sequence record, and per stored sequence |
| Taxonomy | `taxon`, `taxon_name` | NCBI taxon IDs and names, with nested-set columns `left_value` and `right_value` |
| Ontologies | `ontology`, `term`, `term_synonym`, `term_dbxref`, `term_relationship`, `term_relationship_term`, `term_path` | OBO-style terms, synonyms, links and transitive paths |
| Cross-references | `dbxref`, `dbxref_qualifier_value`, `bioentry_dbxref`, `seqfeature_dbxref` | External database IDs and their qualifiers |
| Literature and comments | `reference`, `bioentry_reference`, `comment`, `bioentry_qualifier_value` | Citations, free comments and entry qualifiers |
| Sequence features | `seqfeature`, `seqfeature_relationship`, `seqfeature_path`, `seqfeature_qualifier_value`, `location`, `location_qualifier_value` | Features, their relationships and their coordinates |
| Sequence relationships | `bioentry_relationship`, `bioentry_path` | Links between entries and precomputed paths |

The central table is `bioentry`. A record is identified by its accession, version
and database, and may point to a taxon and a `biosequence` row:

```sql
CREATE TABLE bioentry (
	bioentry_id	    INTEGER PRIMARY KEY,
  	biodatabase_id  INTEGER,
  	taxon_id     	INT(10) ,
  	name		VARCHAR(40) NOT NULL,
  	accession    	VARCHAR(128)  NOT NULL,
  	identifier   	VARCHAR(40) ,
	division	VARCHAR(6),
  	description  	TEXT,
  	version 	SMALLINT  NOT NULL, 
  	UNIQUE (accession,biodatabase_id,version),
    UNIQUE (identifier, biodatabase_id),

    FOREIGN KEY ( taxon_id ) REFERENCES taxon ( taxon_id ),
    FOREIGN KEY ( biodatabase_id ) REFERENCES biodatabase ( biodatabase_id )
);
```

The sequence itself is stored once in `biosequence`, keyed by `bioentry_id`:

```sql
CREATE TABLE biosequence (
  	bioentry_id     INTEGER PRIMARY KEY,
  	version     	SMALLINT, 
  	length      	INT(10),
  	alphabet        VARCHAR(10),
    seq 		LONGTEXT,
    FOREIGN KEY ( bioentry_id ) REFERENCES bioentry ( bioentry_id ) ON DELETE CASCADE
);
```

A feature is a row in `seqfeature` with a type term and a source term. Its
coordinates live in one or more `location` rows, where `start_pos` and `end_pos`
are integers, `strand` is a `TINYINT NOT NULL DEFAULT 0`, and `rank` orders
locations within the feature:

```sql
CREATE TABLE location (
	location_id		INTEGER PRIMARY KEY,
   	seqfeature_id		INTEGER,
	dbxref_id		INT(10),
	term_id			INT(10),
   	start_pos              	INT(10),
   	end_pos                	INT(10),
   	strand             	TINYINT NOT NULL DEFAULT 0,
   	rank          		SMALLINT NOT NULL DEFAULT 0,
    UNIQUE (seqfeature_id, rank),
    FOREIGN KEY ( seqfeature_id ) REFERENCES seqfeature ( seqfeature_id ) ON DELETE CASCADE,
    FOREIGN KEY ( dbxref_id ) REFERENCES dbxref ( dbxref_id ),
    FOREIGN KEY ( term_id ) REFERENCES term ( term_id )
);
```

Qualifier values use a term plus a value and a rank, for example
`seqfeature_qualifier_value` has primary key `(seqfeature_id,term_id,rank)` and a
`value TEXT NOT NULL`, while `bioentry_qualifier_value` stores one value per term
and rank. Ontology relationships are triples of subject, predicate and object
terms; `term_path` adds a `distance` column for the transitive closure.

### Things a reader must cope with

- **A missing comma in `bioentry_path`.** Two foreign key clauses follow one
  another without a comma between them:

  ```sql
    FOREIGN KEY ( term_id ) REFERENCES term ( term_id )
    FOREIGN KEY ( object_bioentry_id ) REFERENCES bioentry ( bioentry_id ) ON DELETE CASCADE,
  ```

  SQLite accepts the script and creates all three foreign keys (a
  `PRAGMA foreign_key_list(bioentry_path)` returns rows for `object_bioentry_id`,
  `subject_bioentry_id` and `term_id`). A stricter SQL parser may reject the
  statement.
- **SQLite primary keys and ROWIDs.** The header explicitly says that
  `INTEGER PRIMARY KEY` is an alias for SQLite's ROWID, which can reuse the IDs
  of deleted rows unless `AUTOINCREMENT` is added. The script chooses the ROWID
  alias for speed.
- **Types are SQLite affinities.** Names such as `LONGTEXT`, `INT(10)`,
  `TINYINT`, `SMALLINT` and `CHAR(1)` describe storage classes; SQLite does not
  enforce the lengths or ranges. Flags are stored as small numbers or one-character
  strings, for example `term.is_obsolete CHAR(1)` and `location.strand` defaulting
  to `0`.
- **Foreign keys need to be enabled on the connection.** The script contains no
  `PRAGMA foreign_keys = ON` statement, so SQLite only enforces the declared
  `FOREIGN KEY` constraints when the client enables that setting.
- **Indexes are partly implicit.** The 37 explicit `CREATE INDEX` statements are
  accompanied by 32 automatic indexes created for `UNIQUE` and primary key
  constraints, so `sqlite_master` shows 69 index entries in total.

## Sources

- [BioSQL schema overview](https://biosql.org/wiki/Schema_Overview): table and
  column documentation for the schema.
- [BioSQL](https://biosql.org/): project home page and schema downloads.
- [Biopython Tests/BioSQL](https://github.com/biopython/biopython/tree/master/Tests/BioSQL):
  the directory containing `biosqldb-sqlite.sql`.
- [SQLite AUTOINCREMENT documentation](https://www.sqlite.org/autoinc.html): the
  ROWID reuse behavior cited by the comments at the top of the script.
