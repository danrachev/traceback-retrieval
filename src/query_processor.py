# turns a record from queries/queries.jsonl into the three query versions:
# raw (the traceback), cleaned (final exception only), context (cleaned + identifiers from user code)
import keyword
import re

# frames that aren't the user's: installed packages, the standard library, compiled pandas code
LIBRARY_FRAME = re.compile(r"site-packages|dist-packages|<frozen |/lib/python\d|\.pyx|\.pxi")
STRING = re.compile(r"""(["'])(.*?)\1""")


def raw_query(record):
    return record["traceback"]


def last_exception(tb):
    # for chained exceptions keep only the last block; frame and caret lines are indented
    block = tb.split("Traceback (most recent call last):")[-1]
    return "\n".join(line for line in block.splitlines() if line.strip() and not line[0].isspace())


def clean_query(record):
    text = last_exception(record["traceback"])
    text = re.sub(r"(?:[A-Za-z]:)?(?:[\w.~-]*[\\/])+[\w.-]*", " ", text)  # paths
    text = re.sub(r"\bline \d+", " ", text)
    text = re.sub(r"\bposition \d+(?:-\d+)?", " ", text)
    text = re.sub(r"\b0x[0-9a-fA-F]+\b|\\x[0-9a-fA-F]{2}", " ", text)  # hex addresses, byte values
    return " ".join(text.split())


def user_lines(tb):
    # source lines shown under the user's own frames
    lines = tb.splitlines()
    found = []
    for i, line in enumerate(lines):
        m = re.match(r'\s*File "(.*?)", line \d+', line)
        if m and not LIBRARY_FRAME.search(m.group(1)) and lines[i + 1].startswith("    "):
            found.append(lines[i + 1].strip())
    return found


def code_terms(code):
    terms = []
    for m in STRING.finditer(code):
        terms += re.findall(r"\.([A-Za-z]\w{0,4})$", m.group(2))  # file extension, e.g. "data.csv"
    code = STRING.sub('""', code)
    code = re.sub(r"#.*", "", code)
    terms += re.findall(r"^\s*(?:from|import)\s+([\w.]+)", code, flags=re.M)  # imported modules
    terms += [name for name in re.findall(r"(\w+)\s*\(", code) if not keyword.iskeyword(name)]  # calls
    terms += re.findall(r"\.([A-Za-z_]\w*)", code)  # attributes and methods
    for m in re.finditer(r"[(,]\s*(\w+)\s*=(?!=)", code):
        before = code[:m.start() + 1]
        if before.count("(") > before.count(")"):  # inside a call, so not "a, b = ..."
            terms.append(m.group(1))
    return terms


def context_query(record):
    code = "\n".join(user_lines(record["traceback"]) + [record["context"]])
    terms = list(dict.fromkeys(code_terms(code)))  # drop repeats, keep order
    return " ".join([clean_query(record)] + terms)
