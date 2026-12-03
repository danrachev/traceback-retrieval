# searches every query with each query version and writes the top 100 to runs/ in TREC run format
# usage (from the repo root):  python src/run_bm25.py
import json
from pathlib import Path

from index_bm25 import search
from query_processor import clean_query, context_query, raw_query

ROOT = Path(__file__).resolve().parent.parent
QUERIES = ROOT / "queries" / "queries.jsonl"
RUNS = ROOT / "runs"
DEPTH = 100
VERSIONS = {"bm25_raw": raw_query, "bm25_clean": clean_query, "bm25_context": context_query}


def main():
    records = [json.loads(line) for line in QUERIES.open()]
    for run_name, make_query in VERSIONS.items():
        out = RUNS / f"{run_name}.run"
        n = 0
        with out.open("w") as f:
            for r in records:
                for rank, (thread_id, score) in enumerate(search(make_query(r), DEPTH), 1):
                    f.write(f"{r['id']} Q0 {thread_id} {rank} {score:.6f} {run_name}\n")
                    n += 1
        print(f"{out.relative_to(ROOT)}: {n} lines for {len(records)} queries")


if __name__ == "__main__":
    main()
