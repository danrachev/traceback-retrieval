# results split by whether the cause is visible in the traceback alone and with the context
# usage (from the repo root):  python src/visibility.py <qrels file>
import csv
import sys

from evaluate import ROOT, RUNS, ndcg10, p5, read_qrels, read_run

LEVELS = ["yes", "partly", "no"]


def main():
    qrels = read_qrels(sys.argv[1])
    query_ids = sorted(qrels, key=lambda q: int(q[1:]))
    run_names = sorted(p.stem for p in RUNS.glob("*.run"))
    runs = {name: read_run(RUNS / f"{name}.run") for name in run_names}
    visible = {r["query_id"]: r for r in csv.DictReader(open(ROOT / "queries" / "cause_visibility.csv"))}

    ndcg = {name: {q: ndcg10(runs[name].get(q, []), qrels[q]) for q in query_ids} for name in run_names}
    prec = {name: {q: p5(runs[name].get(q, []), qrels[q]) for q in query_ids} for name in run_names}

    for column in ["traceback", "context"]:
        print(f"cause visible in the {column}")
        for title, scores in [("nDCG@10", ndcg), ("P@5 (grade 2)", prec)]:
            print(f"{title:<14}{'queries':>8}" + "".join(f"{name:>14}" for name in run_names))
            for level in LEVELS:
                qs = [q for q in query_ids if visible[q][column] == level]
                print(f"{level:<14}{len(qs):>8}" + "".join(f"{sum(scores[name][q] for q in qs) / len(qs):>14.3f}" for name in run_names))
            print()

    print("bm25_context vs bm25_clean on nDCG@10, by context visibility")
    print(f"{'context':<14}{'higher':>8}{'equal':>8}{'lower':>8}")
    for level in LEVELS:
        qs = [q for q in query_ids if visible[q]["context"] == level]
        higher = sum(ndcg["bm25_context"][q] > ndcg["bm25_clean"][q] for q in qs)
        equal = sum(ndcg["bm25_context"][q] == ndcg["bm25_clean"][q] for q in qs)
        print(f"{level:<14}{higher:>8}{equal:>8}{len(qs) - higher - equal:>8}")


if __name__ == "__main__":
    main()
