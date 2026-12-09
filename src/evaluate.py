# evaluates every run in runs/ against a qrels file: ndcg@10, p@5 (grade 2 only), permutation tests
# usage (from the repo root):  python src/evaluate.py <qrels file>
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
QUERIES = ROOT / "queries" / "queries.jsonl"
PAIRS = [("bm25_raw", "bm25_clean"), ("bm25_clean", "bm25_context"), ("bm25_raw", "dense_raw")]
B = 10000
SEED = 42


def read_qrels(path):
    qrels = {}
    for line in open(path):
        query_id, _, thread_id, grade = line.split()
        qrels.setdefault(query_id, {})[thread_id] = int(grade)
    return qrels


def read_run(path):
    run = {}
    for line in open(path):
        query_id, _, thread_id, rank, _, _ = line.split()
        run.setdefault(query_id, []).append((int(rank), thread_id))
    return {q: [t for _, t in sorted(ranked)] for q, ranked in run.items()}


def dcg(grades):
    # course formula: rel_1 + sum over i >= 2 of rel_i / log2(i)
    return sum(g if i == 1 else g / math.log2(i) for i, g in enumerate(grades, 1))


def ndcg10(ranking, judged):
    ideal = dcg(sorted(judged.values(), reverse=True)[:10])
    if ideal == 0:  # nothing graded 1 or 2 for this query
        return 0.0
    return dcg([judged.get(t, 0) for t in ranking[:10]]) / ideal


def p5(ranking, judged):
    return sum(judged.get(t, 0) == 2 for t in ranking[:5]) / 5


def permutation_test(a, b):
    # one-sided: is b better than a? randomly swap each query's pair of scores
    rng = random.Random(SEED)
    diffs = [y - x for x, y in zip(a, b)]
    observed = sum(diffs) / len(diffs)
    count = 0
    for _ in range(B):
        mean = sum(d if rng.random() < 0.5 else -d for d in diffs) / len(diffs)
        if mean >= observed - 1e-12:  # float noise
            count += 1
    return observed, count / B


def print_table(title, scores, run_names, query_ids, shared, groups):
    print(f"{title:<14}" + "".join(f"{name:>14}" for name in run_names))
    for q in query_ids:
        print(f"{q:<14}" + "".join(f"{scores[name][q]:>14.3f}" for name in run_names))
    rows = [("mean", query_ids)]
    if shared:
        rows.append((f"shared ({len(shared)})", shared))
    for g in sorted({groups[q] for q in shared}):
        qs = [q for q in shared if groups[q] == g]
        rows.append((f"group {g} ({len(qs)})", qs))
    for label, qs in rows:
        print(f"{label:<14}" + "".join(f"{sum(scores[name][q] for q in qs) / len(qs):>14.3f}" for name in run_names))
    print()


def main():
    qrels = read_qrels(sys.argv[1])
    query_ids = sorted(qrels, key=lambda q: int(q[1:]))
    groups = {}
    for line in QUERIES.open():
        r = json.loads(line)
        groups[r["id"]] = r["group"]
    shared = [q for q in query_ids if groups[q]]

    run_names = sorted(p.stem for p in RUNS.glob("*.run"))
    ndcg, prec = {}, {}
    for name in run_names:
        run = read_run(RUNS / f"{name}.run")
        ndcg[name] = {q: ndcg10(run.get(q, []), qrels[q]) for q in query_ids}
        prec[name] = {q: p5(run.get(q, []), qrels[q]) for q in query_ids}

    print(f"{len(query_ids)} judged queries, {len(shared)} in shared-error groups\n")
    print_table("nDCG@10", ndcg, run_names, query_ids, shared, groups)
    print_table("P@5 (grade 2)", prec, run_names, query_ids, shared, groups)

    print(f"paired permutation test on nDCG@10 (B = {B}, one-sided, seed {SEED})")
    for a, b in PAIRS:
        diff, p = permutation_test([ndcg[a][q] for q in query_ids], [ndcg[b][q] for q in query_ids])
        print(f"  {b} vs {a}: mean difference {diff:+.3f}, p = {p:.4f}")


if __name__ == "__main__":
    main()
