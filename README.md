# Traceback Retrieval

Evaluation set and query processing for retrieving Stack Overflow threads from pasted Python tracebacks. Course project for CS6200 Information Retrieval (Northeastern University, Fall 2026), Group 18: Daniel Rachev and Shoumik Majumdar.

## Task

Given a Python traceback that a student pastes into a search box, rank Stack Overflow question threads (a question plus its answers) so that threads addressing the student's **specific cause** rank above threads that merely share the error message. Many queries come in groups whose error messages are identical but whose causes differ, so a system that uses only the error message must fail at least one query in each group.

Relevance is graded:

| Grade | Meaning |
| --- | --- |
| 2 | Addresses the query's actual cause and would help fix it |
| 1 | Same error, but no working fix for this cause |
| 0 | Not relevant |

## Repository layout

| Path | Contents |
| --- | --- |
| `queries/scripts/` | One small buggy script per query. A header gives its id, group, description, and narrative. |
| `queries/make_queries.py` | Runs every script and writes `queries/queries.jsonl` (traceback, preceding code, metadata). |
| `queries/queries.jsonl` | Generated queries. Regenerate rather than editing by hand. |
| `queries/cause_visibility.csv` | Per query, whether the cause is visible in the traceback alone and with the context (yes, partly, or no). |
| `qrels/` | Relevance judgments in TREC qrels format. |
| `runs/` | Ranked results from each system in TREC run format. |
| `results/` | Saved output of the evaluation and analysis scripts on `qrels/final.qrels`. |
| `src/` | Collection filtering, indexing, query processing, retrieval, and evaluation code. |
| `data/` | Local only: the filtered collection, indexes, and judging files. Ignored by git. |

## Running the pipeline

Install the requirements with Python 3.13 (`pip install -r requirements.txt`), then run these from the repo root, in order:

1. `python src/build_collection.py` streams the posts from ClickHouse's Parquet copy and writes `data/threads.parquet`. It takes hours; finished years are skipped on a rerun.
2. `python src/index_bm25.py` builds the BM25 index in `data/bm25/`.
3. `python src/index_dense.py` embeds the collection into `data/dense/` (about 30 minutes on a Mac GPU).
4. `python queries/make_queries.py` adds new queries to `queries/queries.jsonl`.
5. `python src/run_bm25.py` writes `runs/bm25_raw.run`, `runs/bm25_clean.run`, and `runs/bm25_context.run`.
6. `python src/run_dense.py` writes `runs/dense_raw.run`.
7. `python src/make_pools.py` writes the judging sheet and the query texts for judges to `data/judging/`. The first time, it also downloads the duplicate links.
8. Judging: each judge grades their own copy of the sheet, following `qrels/guidelines.md` (see `qrels/README.md` for the workflow).
9. `python src/sheet_to_qrels.py <sheet.csv> <qrels file>`
10. `python src/evaluate.py <qrels file>`
11. `python src/agreement.py <qrels judge 1> <qrels judge 2>`
12. `python src/pool_depth.py <qrels file> <k>`
13. `python src/visibility.py <qrels file>`
14. `python src/pool_analysis.py <qrels file>`
15. `python src/failures.py <qrels file>`
16. `python src/tune_weights.py <qrels file>`

`data/` ends up at about 2.5 GB: the yearly question and answer files (about 700 MB), `threads.parquet` and the BM25 index (about 690 MB each), and the dense embeddings (625 MB).

Pools are the union of the top 10 from all four runs. Duplicate-link expansion then follows links from each pooled thread to the thread it was closed as a duplicate of, not the reverse, and adds that thread if it is in the collection.

## Regenerating the queries

```
python queries/make_queries.py
```

Queries already in `queries/queries.jsonl` keep their traceback and context, so existing runs and pools stay valid; only the header fields (group, description, narrative) are refreshed. To regenerate one query, delete its line from `queries.jsonl` and rerun. Daniel runs `make_queries.py` for all new queries so they share one environment.

Tracebacks depend on the Python and pandas versions (ours: Python 3.13.5, pandas 2.3.3), and each query records both. Q9 needs pandas 2.0 or later to fail. Q10 and Q36 run with `-I -S` so that numpy and sklearn are not found.

## Adding a query

Copy an existing script in `queries/scripts/`, name it `qNN_short_name.py`, and fill in its header:

```
# id: Q11
# group: E            (or "none" if the error message is not shared)
# description: one line describing what the student was doing
# narrative: the actual cause, then what earns grade 2 and grade 1
# filename: name shown in the traceback; realistic, and no hint at the cause
```

The script must actually raise the error. Whoever adds a query also adds its row to `queries/cause_visibility.csv`. Then `make_queries.py` is rerun (see above).

## Data and licensing

The collection is built from ClickHouse's Parquet copy of the Stack Overflow data dump (April 2024 snapshot), streamed with DuckDB. Stack Overflow content is licensed under CC BY-SA 4.0. This repository stores only thread IDs and links, not post text. Our queries, narratives, and judgments are released under CC BY-SA 4.0. Code is released under the MIT License (see `LICENSE`).
