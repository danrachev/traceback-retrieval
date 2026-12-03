"""Text processing shared by the BM25 index and the query processor.

Two steps, kept separate because they apply to different inputs:

- strip_html(): for post bodies, which are HTML. Removes tags but keeps their text,
  so the contents of <code> and <pre> blocks survive, then unescapes entities
  (&gt; -> >). Titles and pasted tracebacks are plain text and must NOT go through
  it: they contain things like "<module>" or "<class 'int'>" that look like tags.
- tokenize(): for any plain text. Lowercases, splits into identifier-like tokens,
  removes English stopwords, and does no stemming (stemmers break identifiers).

Tokens are runs of letters, digits and underscores, optionally joined by dots, so
read_csv, NoneType and __init__ stay whole. A dotted token is kept whole and is
also split into its parts: "pd.read_csv" -> "pd.read_csv", "pd", "read_csv".
"""
import html
import re

from bm25s.stopwords import STOPWORDS_EN  # Lucene's 33-word English list

STOPWORDS = frozenset(STOPWORDS_EN)

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_TAG = re.compile(r"<[^>]*>")
_TOKEN = re.compile(r"\w+(?:\.\w+)*")


def strip_html(body):
    """Plain text of an HTML post body (None -> "")."""
    if not body:
        return ""
    body = _COMMENT.sub(" ", body)
    body = _TAG.sub(" ", body)  # a space, so "</p><p>" doesn't glue words together
    return html.unescape(body)


def tokenize(text):
    """List of index terms for plain text, in order, with repeats."""
    tokens = []
    for match in _TOKEN.finditer(text.lower()):
        token = match.group()
        if token not in STOPWORDS:
            tokens.append(token)
        if "." in token:
            tokens.extend(part for part in token.split(".") if part not in STOPWORDS)
    return tokens


def thread_text(title, question_body, answers_body):
    """Plain text of one thread: title + question + answers."""
    return "\n".join([title or "", strip_html(question_body), strip_html(answers_body)])
