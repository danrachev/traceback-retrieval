# converts a filled-in judging sheet (csv) to trec qrels: query_id 0 thread_id grade
# usage (from the repo root):  python src/sheet_to_qrels.py <sheet.csv> <qrels output>
import csv
import sys


def main():
    sheet, out = sys.argv[1], sys.argv[2]
    lines = []
    skipped = 0
    # utf-8-sig: excel and google sheets exports can start with a byte-order mark
    with open(sheet, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            grade = row["grade"].strip()
            if not grade:
                skipped += 1
                continue
            if grade not in ("0", "1", "2"):
                sys.exit(f"bad grade {grade!r} for {row['query_id']} thread {row['thread_id']} (must be 0, 1, or 2)")
            lines.append(f"{row['query_id']} 0 {row['thread_id']} {grade}\n")
    # write only after every row is checked, so a bad sheet leaves no half-written qrels
    with open(out, "w") as f:
        f.writelines(lines)
    print(f"wrote {len(lines)} judgments to {out}, skipped {skipped} rows with no grade")


if __name__ == "__main__":
    main()
