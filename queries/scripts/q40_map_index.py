# id: Q40
# group: none
# description: Parsing a line of scores and taking the first one fails.
# narrative: In Python 3, map() returns an iterator, not a list, so it can't be indexed. Grade 2: threads on wrapping map() in list(). Grade 1: the same message for other iterators, like zip or filter.
# filename: parse_scores.py
line = "0.83 0.41 0.66"
scores = map(float, line.split())
print(scores[0])
