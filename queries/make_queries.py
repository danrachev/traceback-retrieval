"""Update queries.jsonl from the buggy scripts in scripts/.

Each script starts with a header of "# key: value" lines (id, group, description,
narrative, filename, optional run_flags). For a new query we run the script, capture
its real traceback, replace our local paths with a fake student path ending in the
header's filename, and save the traceback plus up to CONTEXT_LINES lines of user code
ending at the failing line.

Queries already in queries.jsonl keep their traceback, context, and versions, so the
runs and pools built from them don't change; only the header fields are refreshed.
To regenerate one query, delete its line from queries.jsonl and rerun.

Usage (from the repo root):  python queries/make_queries.py
Tracebacks depend on the Python and pandas versions; both are recorded per query.
"""
import json, platform, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE / "scripts"
FIXTURES = HERE / "fixtures"
OUT = HERE / "queries.jsonl"
FAKE_DIR = "/Users/student/cs6200/project"   # replaces our real folder in tracebacks
CONTEXT_LINES = 5


def make_fixtures():
    """Create the small data files some scripts read."""
    FIXTURES.mkdir(exist_ok=True)
    # Q3: a CSV saved as UTF-16 (starts with byte-order mark 0xFF 0xFE)
    (FIXTURES / "survey.csv").write_text("doc_id,title\n1,café\n2,naïve\n", encoding="utf-16")
    # Q4: the first bytes of a JPEG (starts with 0xFF 0xD8)
    (FIXTURES / "photo.jpg").write_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01")
    # Q7: header with stray spaces around column names
    (FIXTURES / "sales.csv").write_text("date , region, amount\n2026-01-03,east,120\n")
    # Q8: semicolon-separated file
    (FIXTURES / "sales_eu.csv").write_text("date;region;amount\n2026-01-03;east;120\n")
    # Q29: empty cache file
    (FIXTURES / "cache.json").write_text("")
    # Q30, Q31: small valid JSON files
    (FIXTURES / "config.json").write_text('{"k1": 1.2, "b": 0.75}\n')
    (FIXTURES / "results.json").write_text('{"fish": [3381, 12], "tank": [7]}\n')


def read_header(lines):
    meta, body_start = {}, 0
    for i, line in enumerate(lines):
        m = re.match(r"#\s*(\w+):\s*(.*)", line)
        if not m:
            body_start = i
            break
        meta[m.group(1)] = m.group(2).strip()
    return meta, body_start


def context_for(traceback, script, lines, body_start):
    """User code ending at the last line of this script that appears in the traceback."""
    nums = [int(n) for n in re.findall(rf'File ".*{re.escape(script.name)}", line (\d+)', traceback)]
    if not nums:
        return ""
    end = nums[-1]                       # 1-based line number of the failing line
    start = max(body_start, end - CONTEXT_LINES)
    return "\n".join(lines[start:end])


def pandas_version():
    try:
        import pandas
        return pandas.__version__
    except ImportError:
        return None


def main():
    make_fixtures()
    old = {}
    if OUT.exists():
        for line in OUT.open():
            r = json.loads(line)
            old[r["id"]] = r
    records = []
    new = 0
    for script in sorted(SCRIPTS.glob("q*.py")):
        lines = script.read_text().splitlines()
        meta, body_start = read_header(lines)
        record = {
            "id": meta["id"],
            "group": None if meta.get("group") in (None, "none") else meta["group"],
            "description": meta["description"],
            "narrative": meta["narrative"],
            "script": f"queries/scripts/{script.name}",
        }
        if meta["id"] in old:
            for key in ("traceback", "context", "python", "pandas"):
                record[key] = old[meta["id"]][key]
        else:
            flags = meta.get("run_flags", "").split()
            result = subprocess.run([sys.executable, *flags, str(script)],
                                    cwd=HERE, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"WARNING: {script.name} did not raise an error", file=sys.stderr)
            # header file name instead of ours, which would hint at the cause
            tb = result.stderr.strip().replace(str(script), f"{FAKE_DIR}/{meta['filename']}")
            tb = tb.replace(str(HERE.parent), FAKE_DIR).replace(str(Path.home()), "/Users/student")
            record["traceback"] = tb
            record["context"] = context_for(result.stderr, script, lines, body_start)
            record["python"] = platform.python_version()
            record["pandas"] = pandas_version()
            new += 1
        records.append(record)
    records.sort(key=lambda r: int(r["id"][1:]))
    with OUT.open("w") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records)} queries ({new} new) to {OUT.relative_to(HERE.parent)}")


if __name__ == "__main__":
    main()
