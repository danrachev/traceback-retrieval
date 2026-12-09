# runs/

Ranked results from each system in TREC run format, one file per system and query version:

```
query_id Q0 thread_id rank score run_name
```

`bm25_raw.run`, `bm25_clean.run`, and `bm25_context.run` come from `src/run_bm25.py`, and `dense_raw.run` from `src/run_dense.py`. Each has the top 100 threads per query.
