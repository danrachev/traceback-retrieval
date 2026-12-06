# dense index: all-MiniLM-L6-v2 embeddings of title + start of question body, saved to data/dense/
# usage (from the repo root):  python src/index_dense.py
import time
from functools import lru_cache
from pathlib import Path

import duckdb
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from text import strip_html

DATA = Path(__file__).resolve().parent.parent / "data"
THREADS = DATA / "threads.parquet"
OUT_DIR = DATA / "dense"
MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def load_model():
    return SentenceTransformer(MODEL, device="mps" if torch.backends.mps.is_available() else "cpu")


def doc_text(title, question_body):
    # title first so it survives the model's truncation (256 tokens)
    return title + "\n" + strip_html(question_body)


def embed_docs(model, texts):
    return model.encode(texts, batch_size=128, normalize_embeddings=True, show_progress_bar=True)


def embed_query(model, text):
    # tracebacks end with the error, so cut long ones from the left
    model.tokenizer.truncation_side = "left"
    emb = model.encode(text, normalize_embeddings=True)
    model.tokenizer.truncation_side = "right"
    return emb


@lru_cache(maxsize=None)
def load():
    return load_model(), np.load(OUT_DIR / "embeddings.npy"), np.load(OUT_DIR / "thread_ids.npy")


def search(query_text, k=10):
    model, embeddings, thread_ids = load()
    scores = embeddings @ embed_query(model, query_text)
    top = np.argsort(-scores)[:k]
    return [(int(thread_ids[i]), float(scores[i])) for i in top]


def main():
    rows = duckdb.connect().execute(
        f"SELECT id, title, question_body FROM '{THREADS}' ORDER BY id").fetchall()
    texts = [doc_text(title, body) for _, title, body in rows]
    model = load_model()
    start = time.time()
    embeddings = embed_docs(model, texts)
    print(f"embedded {len(texts):,} threads in {time.time() - start:.0f}s on {model.device}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    np.save(OUT_DIR / "embeddings.npy", embeddings)
    np.save(OUT_DIR / "thread_ids.npy", np.array([r[0] for r in rows], dtype=np.int64))
    size = sum(f.stat().st_size for f in OUT_DIR.iterdir())
    print(f"{size / 1e6:,.0f} MB on disk -> {OUT_DIR.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()
