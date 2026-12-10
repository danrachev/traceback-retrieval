# id: Q26
# group: K
# description: Normalizing term counts per thousand words fails.
# narrative: length // 1000 floors to 0 for a short document, so the next division is by zero. Grade 2: threads on // (floor division) giving 0 where / was meant. Grade 1: this error from empty lists or other zero values.
# filename: normalize.py
counts = {"fish": 3, "tank": 1}
length = sum(counts.values())
scale = length // 1000
for term in counts:
    print(term, counts[term] / scale)
