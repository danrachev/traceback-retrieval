"""BM25 index over the thread collection (data/threads.parquet), built with bm25s.

One document per thread: title + question body + answers, tokenized by text.py.
BM25 with k1=1.2, b=0.75, in Lucene's form (bm25s method "lucene"): each query term adds
    log(1 + (N - df + 0.5) / (df + 0.5)) * tf / (tf + k1 * (1 - b + b * dl / avgdl))
Lucene drops the constant (k1 + 1) factor from the numerator, which doesn't change rankings.

Usage (from the repo root):
    python src/index_bm25.py                 # full index   -> data/bm25/
    python src/index_bm25.py --sample 10000  # test sample  -> data/bm25_sample/

Searching, from Python (with src/ on the path):
    from index_bm25 import search
    search("TypeError 'NoneType' object is not subscriptable", k=10)
    # -> [(thread_id, score), ...], best first
"""
import argparse
import time
from functools import lru_cache
from pathlib import Path

import bm25s
import duckdb
import numpy as np

from text import thread_text, tokenize

DATA = Path(__file__).resolve().parent.parent / "data"
THREADS = DATA / "threads.parquet"
INDEX_DIR = DATA / "bm25"
SAMPLE_DIR = DATA / "bm25_sample"
THREAD_IDS = "thread_ids.npy"  # row i of the index is thread THREAD_IDS[i]
K1, B = 1.2, 0.75
SAMPLE_SEED = 42


def read_threads(sample=None, batch=5000):
    """Yield (id, title, question_body, answers_body), ordered by thread id."""
    src = f"'{THREADS}'"
    if sample:
        src = f"(SELECT * FROM {src} USING SAMPLE reservoir({sample} ROWS) REPEATABLE ({SAMPLE_SEED}))"
    cur = duckdb.connect().execute(
        f"SELECT id, title, question_body, answers_body FROM {src} ORDER BY id")
    while rows := cur.fetchmany(batch):
        yield from rows


def build(out_dir, sample=None):
    start = time.time()
    # Map tokens to integer ids as we go: a list of ints per document takes far less
    # memory than a list of strings, and bm25s accepts (token ids, vocabulary).
    vocab, corpus, thread_ids = {}, [], []
    for i, (thread_id, title, question, answers) in enumerate(read_threads(sample), 1):
        tokens = tokenize(thread_text(title, question, answers))
        corpus.append([vocab.setdefault(t, len(vocab)) for t in tokens])
        thread_ids.append(thread_id)
        if i % 50_000 == 0:
            print(f"  tokenized {i:,} threads ({time.time() - start:.0f}s)", flush=True)
    n_tokens = sum(map(len, corpus))
    tokenized = time.time()
    print(f"Tokenized {len(corpus):,} threads: {n_tokens:,} tokens, "
          f"{len(vocab):,} distinct, in {tokenized - start:.0f}s", flush=True)

    retriever = bm25s.BM25(k1=K1, b=B, method="lucene")
    retriever.index((corpus, vocab), create_empty_token=False, show_progress=False)
    del corpus
    out_dir.mkdir(parents=True, exist_ok=True)
    retriever.save(out_dir, show_progress=False)
    np.save(out_dir / THREAD_IDS, np.array(thread_ids, dtype=np.int64))

    size = sum(f.stat().st_size for f in out_dir.iterdir())
    print(f"Indexed in {time.time() - tokenized:.0f}s; total {time.time() - start:.0f}s; "
          f"{size / 1e6:,.0f} MB on disk -> {out_dir.relative_to(DATA.parent)}")


@lru_cache(maxsize=None)
def load(index_dir=INDEX_DIR):
    """(retriever, thread_ids) for an index directory, loaded once per process."""
    index_dir = Path(index_dir)
    return bm25s.BM25.load(index_dir), np.load(index_dir / THREAD_IDS)


def search(query_text, k=10, index_dir=INDEX_DIR):
    """Top k threads for plain query text: [(thread_id, score), ...], best first.

    The query goes through the same tokenize() as the documents; a token that
    appears n times in the query counts n times. Threads scoring 0 (no query term)
    are left out, so fewer than k results can come back. Ties go to the lower id.
    """
    retriever, thread_ids = load(Path(index_dir))
    token_ids = retriever.get_tokens_ids(tokenize(query_text))  # drops unknown terms
    if not token_ids:
        return []
    scores = retriever.get_scores_from_ids(token_ids)
    k = min(k, len(scores))
    top = np.argpartition(-scores, k - 1)[:k]
    top = top[np.lexsort((top, -scores[top]))]
    return [(int(thread_ids[i]), float(scores[i])) for i in top if scores[i] > 0]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--sample", type=int, metavar="N",
                        help=f"index a random sample of N threads into {SAMPLE_DIR.name}/")
    args = parser.parse_args()
    build(SAMPLE_DIR if args.sample else INDEX_DIR, args.sample)


if __name__ == "__main__":
    main()
