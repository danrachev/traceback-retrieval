"""Build the thread collection from ClickHouse's Parquet copy of the Stack Overflow
dump (snapshot as of April 2024), streaming it with DuckDB instead of downloading it.

Pass 1 (questions): python-tagged questions with at least one answer whose title or
body contains a Python traceback or an exception name (e.g. "TypeError"), plus the
canonical threads in CANONICAL_IDS regardless of the filter.
Pass 2 (answers): every answer to those questions, from all years.
Finally: data/threads.parquet, one row per thread (question plus its answers).

Each year is saved separately, so the script can be stopped (Ctrl+C) and rerun:
finished years are skipped.

Usage (from the repo root):  python src/build_collection.py
"""
import os
import sys
import time
from pathlib import Path

import duckdb

URL = os.environ.get(
    "SO_POSTS_URL",
    "https://datasets-documentation.s3.eu-west-3.amazonaws.com/stackoverflow/parquet/posts/{year}.parquet",
)
YEARS = range(2008, 2025)
DATA = Path(__file__).resolve().parent.parent / "data"
Q_DIR, A_DIR = DATA / "questions", DATA / "answers"
THREADS = DATA / "threads.parquet"

# Known canonical threads that are likely grade-2 results but may not contain a
# traceback (e.g. "Why does list.sort() return None?"). Always included.
CANONICAL_IDS = [
    7301110,   # Why does "return list.sort()" return None, not the list?
    5466618,   # 'too many values to unpack', iterating over a dict
    48595277,  # Pandas read_csv doesn't work on csv file in Python 3 (UTF-16)
    19306963,  # How to split two values by commas
    56815086,  # Pandas groupby is giving KeyError even when the key exists
    44723844,  # Mess with multiple versions of pip to install numpy
]

PYTHON_TAG = r"\|python[^|]*\|"                       # |python|, |python-3.x|, ...
ERROR_NAME = r"\b[A-Z][A-Za-z]*(Error|Exception)\b"  # TypeError, KeyError, ...


def questions_sql(src):
    ids = ", ".join(map(str, CANONICAL_IDS))
    return f"""
        SELECT Id AS id, decode(Title) AS title, decode(Body) AS body, decode(Tags) AS tags,
               Score AS score, AnswerCount AS answer_count,
               AcceptedAnswerId AS accepted_answer_id, CreationDate AS created
        FROM '{src}'
        WHERE PostTypeId = 1 AND (
            Id IN ({ids})
            OR (AnswerCount > 0
                AND regexp_matches(decode(Tags), '{PYTHON_TAG}')
                AND (contains(decode(Body), 'Traceback (most recent call last)')
                     OR regexp_matches(decode(Title) || ' ' || decode(Body), '{ERROR_NAME}')))
        )"""


def answers_sql(src):
    return f"""
        SELECT Id AS id, TRY_CAST(decode(ParentId) AS BIGINT) AS question_id,
               decode(Body) AS body, Score AS score
        FROM '{src}'
        WHERE PostTypeId = 2
          AND TRY_CAST(decode(ParentId) AS BIGINT) IN (SELECT id FROM question_ids)"""


def run_pass(con, name, out_dir, make_sql):
    """Run one pass over all years; return the years that failed."""
    out_dir.mkdir(parents=True, exist_ok=True)
    failed = []
    for year in YEARS:
        out = out_dir / f"{year}.parquet"
        if out.exists():
            print(f"{name} {year}: already done, skipping")
            continue
        start = time.time()
        tmp = out.with_suffix(".tmp")
        try:
            con.execute(f"COPY ({make_sql(URL.format(year=year))}) TO '{tmp}' (FORMAT parquet)")
        except Exception as e:  # missing year, network error, bad bytes, ...
            print(f"{name} {year}: FAILED ({str(e).splitlines()[0][:120]})", file=sys.stderr)
            tmp.unlink(missing_ok=True)
            failed.append(year)
            continue
        tmp.rename(out)            # only finished years get a real file name
        n = con.execute(f"SELECT count(*) FROM '{out}'").fetchone()[0]
        print(f"{name} {year}: {n:,} rows in {time.time() - start:.0f}s")
    return failed


def stop_if_failed(name, failed):
    # Pass 2 must see every question, or a rerun would skip finished answer years and
    # leave the late questions without answers; so stop here and let a rerun retry.
    if failed:
        sys.exit(f"{name}: years {failed} failed; rerun to retry them before continuing.")


def main():
    con = duckdb.connect()
    if URL.startswith("http"):
        con.execute("INSTALL httpfs; LOAD httpfs;")

    print("Pass 1: questions")
    stop_if_failed("questions", run_pass(con, "questions", Q_DIR, questions_sql))

    con.execute(f"CREATE TABLE question_ids AS SELECT id FROM '{Q_DIR}/*.parquet'")
    print("Pass 2: answers")
    stop_if_failed("answers", run_pass(con, "answers", A_DIR, answers_sql))

    print("Assembling threads")
    con.execute(f"""
        COPY (
            SELECT q.id, q.title, q.body AS question_body, q.tags, q.score, q.created,
                   q.accepted_answer_id, count(a.id) AS n_answers,
                   string_agg(a.body, '\n\n' ORDER BY (a.id = q.accepted_answer_id) DESC, a.score DESC)
                       AS answers_body
            FROM '{Q_DIR}/*.parquet' q
            LEFT JOIN '{A_DIR}/*.parquet' a ON a.question_id = q.id
            GROUP BY ALL
        ) TO '{THREADS}' (FORMAT parquet)""")

    total, with_answers = con.execute(
        f"SELECT count(*), count(*) FILTER (WHERE n_answers > 0) FROM '{THREADS}'").fetchone()
    print(f"\n{total:,} threads ({with_answers:,} with answers) -> {THREADS.relative_to(DATA.parent)}")

    found = {r[0] for r in con.execute(
        f"SELECT id FROM '{THREADS}' WHERE id IN ({', '.join(map(str, CANONICAL_IDS))})").fetchall()}
    for cid in CANONICAL_IDS:
        print(f"  canonical {cid}: {'found' if cid in found else 'MISSING'}")


if __name__ == "__main__":
    main()
