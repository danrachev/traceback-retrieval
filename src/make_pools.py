# judging pools: top 10 from each run plus duplicate-link targets, written as a csv sheet to data/judging/
# usage (from the repo root):  python src/make_pools.py
import csv
import json
import random
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
THREADS = DATA / "threads.parquet"
LINKS = DATA / "duplicate_links.parquet"
LINKS_URL = "https://datasets-documentation.s3.eu-west-3.amazonaws.com/stackoverflow/parquet/postlinks.parquet"
RUNS = ["bm25_raw", "bm25_clean", "bm25_context", "dense_raw"]
DEPTH = 10
SHEET = DATA / "judging" / "judging_sheet.csv"
JUDGE_QUERIES = DATA / "judging" / "queries_for_judges.md"
QUERIES = ROOT / "queries" / "queries.jsonl"
SEED = 42


def read_top(run_name):
    top = {}
    for line in open(ROOT / "runs" / f"{run_name}.run"):
        query_id, _, thread_id, rank, _, _ = line.split()
        if int(rank) <= DEPTH:
            top.setdefault(query_id, set()).add(int(thread_id))
    return top


def main():
    con = duckdb.connect()
    if not LINKS.exists():
        # LinkTypeId 3: PostId was closed as a duplicate of RelatedPostId
        con.execute("INSTALL httpfs; LOAD httpfs;")
        con.execute(f"""COPY (SELECT PostId AS post_id, RelatedPostId AS target_id FROM '{LINKS_URL}'
                        WHERE LinkTypeId = 3) TO '{LINKS}' (FORMAT parquet)""")

    pools = {}
    for run_name in RUNS:
        for query_id, thread_ids in read_top(run_name).items():
            pools.setdefault(query_id, set()).update(thread_ids)

    # follow links from pooled threads to their targets only, and only if the target is in our collection
    pooled = ", ".join(str(t) for pool in pools.values() for t in pool)
    targets = {}
    for post_id, target_id in con.execute(f"""
            SELECT post_id, target_id FROM '{LINKS}'
            WHERE post_id IN ({pooled}) AND target_id IN (SELECT id FROM '{THREADS}')""").fetchall():
        targets.setdefault(post_id, set()).add(target_id)

    rng = random.Random(SEED)
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    all_ids = set()
    rows = []
    for query_id in sorted(pools, key=lambda q: int(q[1:])):
        pool = pools[query_id]
        added = set().union(*(targets.get(t, set()) for t in pool)) - pool
        pool = sorted(pool | added)
        rng.shuffle(pool)  # so the order doesn't show which system found a thread
        rows += [(query_id, t) for t in pool]
        all_ids.update(pool)
        print(f"{query_id}: {len(pool)} threads ({len(added)} from duplicate links)")

    titles = dict(con.execute(
        f"SELECT id, title FROM '{THREADS}' WHERE id IN ({', '.join(map(str, all_ids))})").fetchall())
    with SHEET.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["query_id", "thread_id", "link", "title", "grade", "notes"])
        for query_id, t in rows:
            writer.writerow([query_id, t, f"https://stackoverflow.com/questions/{t}", titles[t], "", ""])
    print(f"total: {len(rows)} query-thread pairs, {len(all_ids)} unique threads -> {SHEET.relative_to(ROOT)}")

    # queries to read next to the sheet
    with JUDGE_QUERIES.open("w") as f:
        f.write("# Queries for judges\n")
        for line in QUERIES.open():
            r = json.loads(line)
            f.write(f"\n## {r['id']} (group {r['group'] or 'none'})\n\n")
            f.write(f"Traceback:\n\n```\n{r['traceback']}\n```\n\n")
            f.write(f"Context (user code up to the failing line):\n\n```\n{r['context']}\n```\n\n")
            f.write(f"Narrative: {r['narrative']}\n")
    print(f"query texts for judges -> {JUDGE_QUERIES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
