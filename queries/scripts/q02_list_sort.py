# id: Q2
# group: A
# description: Sorting retrieval scores and taking the top one fails.
# narrative: list.sort() sorts in place and returns None. Grade 2: threads on sort() returning None (use sorted()). Grade 1: other sources of None.
# filename: rank.py
scores = [0.42, 0.91, 0.17, 0.66]
ranked = scores.sort(reverse=True)
top_score = ranked[0]
