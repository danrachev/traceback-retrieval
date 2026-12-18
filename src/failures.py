# queries where the context version did not beat the cleaned version on nDCG@10
# usage (from the repo root):  python src/failures.py <qrels file>
import csv
import json
import sys

from evaluate import QUERIES, ROOT, RUNS, ndcg10, read_qrels, read_run
from query_processor import clean_query, context_query


def main():
    qrels = read_qrels(sys.argv[1])
    query_ids = sorted(qrels, key=lambda q: int(q[1:]))
    run_names = sorted(p.stem for p in RUNS.glob("*.run"))
    runs = {name: read_run(RUNS / f"{name}.run") for name in run_names}
    records = {}
    for line in QUERIES.open():
        r = json.loads(line)
        records[r["id"]] = r
    visible = {r["query_id"]: r for r in csv.DictReader(open(ROOT / "queries" / "cause_visibility.csv"))}

    failed = []
    for q in query_ids:
        clean = ndcg10(runs["bm25_clean"].get(q, []), qrels[q])
        context = ndcg10(runs["bm25_context"].get(q, []), qrels[q])
        if context <= clean:
            failed.append((q, clean, context))
    print(f"{len(failed)} of {len(query_ids)} queries where bm25_context is not higher than bm25_clean on nDCG@10\n")

    for q, clean, context in failed:
        r = records[q]
        # the context version is the cleaned query followed by the added terms
        added = context_query(r)[len(clean_query(r)):].split()
        print(f"{q}  group {r['group'] or 'none'}  visible in traceback: {visible[q]['traceback']}, with context: {visible[q]['context']}")
        print(f"  added terms: {' '.join(added) or '(none)'}")
        print(f"  nDCG@10: bm25_clean {clean:.3f}, bm25_context {context:.3f}")
        for name in run_names:
            top = runs[name].get(q, [])[:5]
            print(f"  {name:<14}" + "  ".join(f"{t} ({qrels[q][t]})" for t in top))
        print()


if __name__ == "__main__":
    main()
