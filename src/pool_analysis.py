# how complete are the pools? judged fraction below the pool depth, and grade-2 threads found by one run or none
# usage (from the repo root):  python src/pool_analysis.py <qrels file>
import sys

from evaluate import RUNS, read_qrels, read_run


def main():
    qrels = read_qrels(sys.argv[1])
    query_ids = sorted(qrels, key=lambda q: int(q[1:]))
    run_names = sorted(p.stem for p in RUNS.glob("*.run"))
    runs = {name: read_run(RUNS / f"{name}.run") for name in run_names}
    top10 = {name: {q: set(runs[name].get(q, [])[:10]) for q in query_ids} for name in run_names}

    print(f"{len(query_ids)} judged queries\n")
    print(f"{'run':<14}{'judged 11-20':>14}{'unique 2s':>11}{'queries':>9}")
    for name in run_names:
        judged = 0
        for q in query_ids:
            below = runs[name].get(q, [])[10:20]
            judged += sum(t in qrels[q] for t in below) / len(below)
        unique, unique_queries = 0, 0
        for q in query_ids:
            others = set().union(*(top10[n][q] for n in run_names if n != name))
            found = [t for t in top10[name][q] if qrels[q].get(t) == 2 and t not in others]
            unique += len(found)
            unique_queries += len(found) > 0
        print(f"{name:<14}{judged / len(query_ids):>14.3f}{unique:>11}{unique_queries:>9}")

    # these can only have come in through duplicate links
    missed = {}
    for q in query_ids:
        pooled = set().union(*(top10[n][q] for n in run_names))
        missed[q] = sum(g == 2 and t not in pooled for t, g in qrels[q].items())
    print(f"\ngrade-2 threads in no run's top 10: {sum(missed.values())}")
    for q in query_ids:
        print(f"{q:<6}{missed[q]:>3}")


if __name__ == "__main__":
    main()
