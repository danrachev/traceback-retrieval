# tunes a weight w for the code-context terms, score = bm25(cleaned) + w * bm25(code terms),
# with leave-one-query-out cross-validation on condensed lists (unjudged threads dropped)
# usage (from the repo root):  python src/tune_weights.py <qrels file>
import json
import sys

import numpy as np

from evaluate import QUERIES, ndcg10, p5, permutation_test, read_qrels
from index_bm25 import load
from query_processor import clean_query, context_query
from text import tokenize

WEIGHTS = [0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3]


def bm25_scores(retriever, text):
    # full score array over the collection; all zeros if no term is in the index
    return retriever.get_scores_from_ids(retriever.get_tokens_ids(tokenize(text)))


def best_first(rows, scores):
    # same order as index_bm25.search: ties to the lower id, zero scores left out
    rows = rows[np.lexsort((rows, -scores[rows]))]
    return rows[scores[rows] > 0]


def main():
    qrels = read_qrels(sys.argv[1])
    query_ids = sorted(qrels, key=lambda q: int(q[1:]))
    records = {}
    for line in QUERIES.open():
        r = json.loads(line)
        records[r["id"]] = r
    retriever, thread_ids = load()

    ndcg = {w: {} for w in WEIGHTS}
    prec = {w: {} for w in WEIGHTS}
    judged = {w: {} for w in WEIGHTS}
    for q in query_ids:
        r = records[q]
        # the context version is the cleaned query followed by the added terms
        clean = clean_query(r)
        code = context_query(r)[len(clean):]
        clean_scores = bm25_scores(retriever, clean)
        code_scores = bm25_scores(retriever, code)
        # index rows are in thread id order
        rows = np.searchsorted(thread_ids, [int(t) for t in qrels[q]])
        for w in WEIGHTS:
            scores = clean_scores + w * code_scores
            top = best_first(np.argpartition(-scores, 9)[:10], scores)
            judged[w][q] = sum(str(thread_ids[i]) in qrels[q] for i in top) / len(top)
            condensed = [str(thread_ids[i]) for i in best_first(rows, scores)]
            ndcg[w][q] = ndcg10(condensed, qrels[q])
            prec[w][q] = p5(condensed, qrels[q])

    loo_ndcg, loo_prec, chosen = {}, {}, {w: 0 for w in WEIGHTS}
    for q in query_ids:
        others = [o for o in query_ids if o != q]
        # max keeps the first of equal values, so ties go to the smaller w
        w = max(WEIGHTS, key=lambda w: sum(ndcg[w][o] for o in others) / len(others))
        chosen[w] += 1
        loo_ndcg[q] = ndcg[w][q]
        loo_prec[q] = prec[w][q]

    n = len(query_ids)
    print(f"{n} judged queries, condensed lists\n")
    print(f"{'w':<8}{'nDCG@10':>10}{'P@5':>10}{'judged top 10':>15}{'chosen':>8}")
    for w in WEIGHTS:
        print(f"{w:<8}{sum(ndcg[w].values()) / n:>10.3f}{sum(prec[w].values()) / n:>10.3f}"
              f"{sum(judged[w].values()) / n:>15.3f}{chosen[w]:>8}")

    print(f"\n{'':<16}{'nDCG@10':>10}{'P@5':>10}")
    for label, a, b in [("w = 0", ndcg[0], prec[0]), ("w = 1", ndcg[1], prec[1]), ("leave-one-out", loo_ndcg, loo_prec)]:
        print(f"{label:<16}{sum(a.values()) / n:>10.3f}{sum(b.values()) / n:>10.3f}")

    diff, p = permutation_test([ndcg[0][q] for q in query_ids], [loo_ndcg[q] for q in query_ids])
    print(f"\nleave-one-out vs w = 0 on nDCG@10 (one-sided): mean difference {diff:+.3f}, p = {p:.4f}")


if __name__ == "__main__":
    main()
