# qrels/

Relevance judgments in TREC qrels format, one line per judged thread:

```
query_id 0 thread_id grade
```

Example: `Q2 0 7301110 2`. `thread_id` is the Stack Overflow question ID (the number in `stackoverflow.com/questions/<id>`); for an answer link, use its question's ID. Grades are 0, 1, or 2 (see the main README).

`src/make_pools.py` overwrites `data/judging/judging_sheet.csv` every time it runs, so each judge grades only in their own copy of the sheet. The two copies become `qrels/daniel.qrels` and `qrels/shoumik.qrels` (with `src/sheet_to_qrels.py`), and kappa is computed on the shared queries with `src/agreement.py` before any discussion. After the disagreements are discussed, a third copy holds the agreed grades for the shared queries plus each judge's grades for their own queries, and `src/sheet_to_qrels.py` turns it into `qrels/final.qrels`.
