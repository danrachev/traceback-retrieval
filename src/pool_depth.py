# how much do the results change with shallower pools? judged threads outside a depth-k pool count as unjudged
# usage (from the repo root):  python src/pool_depth.py <qrels file> <k>
import sys
from pathlib import Path

import duckdb

from evaluate import RUNS, ndcg10, p5, read_qrels, read_run

DATA = Path(__file__).resolve().parent.parent / "data"


def main():
    qrels = read_qrels(sys.argv[1])
    k = int(sys.argv[2])
    query_ids = sorted(qrels, key=lambda q: int(q[1:]))
    run_names = sorted(p.stem for p in RUNS.glob("*.run"))
    runs = {name: read_run(RUNS / f"{name}.run") for name in run_names}

    # same pooling as make_pools.py, but with the top k: union of the runs, then duplicate-link targets
    pools = {q: set() for q in query_ids}
    for run in runs.values():
        for q in query_ids:
            pools[q].update(run.get(q, [])[:k])
    pooled = ", ".join(t for pool in pools.values() for t in pool)
    targets = {}
    for post_id, target_id in duckdb.sql(f"""
            SELECT post_id, target_id FROM '{DATA / "duplicate_links.parquet"}'
            WHERE post_id IN ({pooled}) AND target_id IN (SELECT id FROM '{DATA / "threads.parquet"}')""").fetchall():
        targets.setdefault(str(post_id), set()).add(str(target_id))
    for q in query_ids:
        pools[q] |= set().union(*(targets.get(t, set()) for t in pools[q]))

    shallow = {q: {t: g for t, g in qrels[q].items() if t in pools[q]} for q in query_ids}
    kept = sum(len(shallow[q]) for q in query_ids)
    total = sum(len(qrels[q]) for q in query_ids)
    print(f"{len(query_ids)} judged queries, depth {k} pool keeps {kept} of {total} judged pairs\n")

    for title, metric in [("nDCG@10", ndcg10), ("P@5 (grade 2)", p5)]:
        full, cut = {}, {}
        for name in run_names:
            full[name] = sum(metric(runs[name].get(q, []), qrels[q]) for q in query_ids) / len(query_ids)
            cut[name] = sum(metric(runs[name].get(q, []), shallow[q]) for q in query_ids) / len(query_ids)
        print(f"{title:<14}{'full pool':>12}{f'depth {k}':>12}")
        for name in run_names:
            print(f"{name:<14}{full[name]:>12.3f}{cut[name]:>12.3f}")
        same = sorted(run_names, key=lambda n: -full[n]) == sorted(run_names, key=lambda n: -cut[n])
        print(f"same system order: {'yes' if same else 'no'}\n")


if __name__ == "__main__":
    main()
