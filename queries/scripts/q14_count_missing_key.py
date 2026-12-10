# id: Q14
# group: F
# description: Counting term frequencies in a document fails on the first word.
# narrative: counts[term] += 1 reads the key before it was ever set. Grade 2: threads on incrementing a missing dict key (dict.get(key, 0), defaultdict, Counter, or setting it first). Grade 1: this error because the key is spelled differently or is stored somewhere else.
# filename: word_counts.py
doc = "fish tank fish food"
counts = {}
for term in doc.split():
    counts[term] += 1
