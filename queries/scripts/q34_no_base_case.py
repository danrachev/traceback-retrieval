# id: Q34
# group: none
# description: Flattening a nested list of document ids fails.
# narrative: The recursive function has no base case for items that aren't lists, so it keeps recursing into strings (a one-letter string loops over itself forever). Grade 2: threads on a missing base case in a recursive function, e.g. checking isinstance(item, list). Grade 1: the same message from correct recursion that is just too deep (sys.setrecursionlimit).
# filename: flatten.py
def flatten(items):
    result = []
    for item in items:
        result.extend(flatten(item))
    return result

print(flatten([["doc_1", "doc_2"], ["doc_3"]]))
