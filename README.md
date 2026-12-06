# Traceback Retrieval

Evaluation set and query processing for retrieving Stack Overflow threads from pasted Python tracebacks. Course project for CS6200 Information Retrieval (Northeastern University, Fall 2026), Group 18: Daniel Rachev and Shoumik Majumdar.

## Task

Given a Python traceback that a student pastes into a search box, rank Stack Overflow question threads (a question plus its answers) so that threads addressing the student's **specific cause** rank above threads that merely share the error message. Many queries come in groups whose error messages are identical but whose causes differ, so a system that uses only the error message must fail at least one query in each group.

Relevance is graded:

| Grade | Meaning |
| --- | --- |
| 2 | Addresses the query's actual cause and would help fix it |
| 1 | Same error, different cause |
| 0 | Not relevant |

## Repository layout

| Path | Contents |
| --- | --- |
| `queries/scripts/` | One small buggy script per query. A header gives its id, group, description, and narrative. |
| `queries/make_queries.py` | Runs every script and writes `queries/queries.jsonl` (traceback, preceding code, metadata). |
| `queries/queries.jsonl` | Generated queries. Regenerate rather than editing by hand. |
| `qrels/` | Relevance judgments in TREC qrels format. |
| `runs/` | Ranked results from each system in TREC run format. |
| `src/` | Collection filtering, indexing, query processing, retrieval, and evaluation code. |
| `data/` | Local only: the Stack Overflow dump and indexes. Ignored by git. |

## Regenerating the queries

```
python queries/make_queries.py
```

Tracebacks depend on the Python and pandas versions (ours: Python 3.12, pandas 3.0), and each query records both. Q9 needs pandas 2.0 or later to fail. Q10 runs with `-I -S` so that numpy is not found.

## Adding a query

Copy an existing script in `queries/scripts/`, name it `qNN_short_name.py`, and fill in its header:

```
# id: Q11
# group: E            (or "none" if the error message is not shared)
# description: one line describing what the student was doing
# narrative: the actual cause, then what earns grade 2 and grade 1
# filename: name shown in the traceback; realistic, and no hint at the cause
```

The script must actually raise the error. Then rerun `make_queries.py`.

## Data and licensing

The collection is built from the Stack Overflow data dump (downloaded from Stack Overflow account settings). Stack Overflow content is licensed under CC BY-SA 4.0. This repository stores only thread IDs and links, not post text. Our queries, narratives, and judgments are released under CC BY-SA 4.0. Code is released under the MIT License (see `LICENSE`).
