# COM2058 · SQL Labs

The COM2058 database workbook, rebuilt as a runnable, self-contained site:
eight labs, 19 tables and 51 SQL queries, executed by a real SQLite engine in
the browser.

**Live site:** <https://umutalperencengiz.github.io/SQLSeveralQueries/>

The repository starts from the original course handouts (DOCX + PDF). The
`docs/` folder adds an interactive layer on top: every dataset reconstructed,
every exercise answered, and every query runnable without installing MySQL.

## What is inside

| Lab | Topic | Tables | Queries |
| --- | --- | ---: | ---: |
| 01 | MySQL basics — create, insert, select | 1 | 3 |
| 02 | `SELECT` · `WHERE` · `LIKE` · `IN` · `BETWEEN` · `ORDER BY` | 2 | 15 |
| 03 | Aggregate questions — `COUNT`, `AVG`, `MAX` | 1 | 7 |
| 04 | `GROUP BY` and `HAVING` | 2 | 7 |
| 05 | Joins, subqueries and relational division | 4 | 8 |
| 06 | Three-table joins and revenue | 3 | 6 |
| 07 | ER modelling and cardinality (no dataset) | — | — |
| 08 | COMPANY schema and relational algebra | 6 | 5 |

The site has five sections:

- **Console** — query library with search and lab filters, a SQL editor with
  line numbers, result grid, error display, copy-to-clipboard and CSV export.
- **Labs** — the brief, key ideas, every exercise, source figures and links to
  the original handouts.
- **Schema** — every table with columns, keys, foreign keys, sample rows and the
  exact `CREATE` statement.
- **Reference** — working examples for the clauses the labs cover.
- **Downloads** — the original DOCX/PDF files plus the database as SQLite and
  plain SQL.

## Run it locally

The console loads the database with `fetch`, so it must be served over HTTP.
Opening `docs/index.html` directly from disk will show a friendly error.

```powershell
cd docs
python -m http.server 8000
# then open http://127.0.0.1:8000/
```

No build step, no npm install, no network access required. The fonts are the
only optional remote asset; the SQL engine, database and handouts are local.

## How the data was rebuilt

The handouts contain screenshots of tables, not SQL dump files. Each table in
`docs/assets/data/seed.sql` was reconstructed from the printed rows, the
figures in Labs 3–6, and the COMPANY state in Lab 8 Figure 3.6. Where a value
was not visible, the query answer was checked against the handout's stated
result.

- `docs/assets/data/com2058.sqlite` — the exact database the browser opens.
- `docs/assets/data/seed.sql` — the same 19 tables as readable SQLite DDL and
  inserts.
- `docs/assets/js/content.js` — generated lab/query/table metadata.
- `tools/generate_data.py` — rebuilds all three from a single Python source of
  truth and validates every query before writing the files.

```powershell
python tools/generate_data.py
```

The generator uses only the Python standard library (`sqlite3`, `json`). It
prints each query and its row count, and fails loudly if a query no longer
compiles.

## MySQL vs SQLite

The course was taught with MySQL 5.1; the interactive console runs SQLite via
[sql.js](https://github.com/sql-js/sql.js/) 1.17.0 (MIT), compiled to
WebAssembly. The lab queries are written to work in both, with a few deliberate
adjustments:

- Dates are stored as ISO text (`1996-09-02`) rather than MySQL `DATE` values.
- `LIKE` is ASCII case-insensitive in SQLite by default; the reference examples
  use `LOWER()` when the intent must be explicit.
- SQLite permits selecting non-grouped columns, but the examples always group
  every non-aggregate column because that is the portable, correct habit.
- Lab 8's relational-algebra questions are translated into `JOIN`, `EXCEPT` and
  double-`NOT EXISTS` queries. Two of them correctly return zero rows for the
  Figure 3.6 state.

## Repository layout

```text
.
├── COM2058_LAB*.docx / *.pdf     original handouts
├── docs/                         GitHub Pages site
│   ├── index.html
│   ├── .nojekyll
│   └── assets/
│       ├── css/style.css
│       ├── js/console.js
│       ├── js/content.js         generated
│       ├── data/com2058.sqlite   generated
│       ├── data/seed.sql         generated
│       ├── img/                  figures and social card
│       ├── labs/                 handouts served by the site
│       └── vendor/               sql.js + WASM
└── tools/generate_data.py        data/query generator
```

## Credits

Course material: COM2058, Department of Computer Engineering, Ankara
University. The original DOCX and PDF files are included unchanged and remain
the authoritative version of each assignment.

This is an unofficial study companion, not an official course resource. The
interactive layer, reconstructed datasets and answers were built for learning
and should not be treated as a grading key.
