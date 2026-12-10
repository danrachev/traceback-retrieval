# id: Q33
# group: none
# description: Counting bigrams with a dict fails.
# narrative: Each bigram is a list, and lists can't be dict keys; a tuple works. Grade 2: threads on using a list as a dict key or set item (convert it to a tuple). Grade 1: the same message with a different underlying problem.
# filename: bigrams.py
tokens = ["tropical", "fish", "tank", "fish", "food"]
counts = {}
for i in range(len(tokens) - 1):
    pair = [tokens[i], tokens[i + 1]]
    counts[pair] = counts.get(pair, 0) + 1
