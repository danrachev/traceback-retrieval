# searches every raw traceback with the dense index and writes the top 100 to runs/dense_raw.run
# usage (from the repo root):  python src/run_dense.py
import json
from pathlib import Path

from index_dense import search
from query_processor import raw_query

ROOT = Path(__file__).resolve().parent.parent
QUERIES = ROOT / "queries" / "queries.jsonl"
OUT = ROOT / "runs" / "dense_raw.run"
DEPTH = 100
RUN_NAME = "dense_raw"


def main():
    records = [json.loads(line) for line in QUERIES.open()]
    n = 0
    with OUT.open("w") as f:
        for r in records:
            for rank, (thread_id, score) in enumerate(search(raw_query(r), DEPTH), 1):
                f.write(f"{r['id']} Q0 {thread_id} {rank} {score:.6f} {RUN_NAME}\n")
                n += 1
    print(f"{OUT.relative_to(ROOT)}: {n} lines for {len(records)} queries")


if __name__ == "__main__":
    main()
