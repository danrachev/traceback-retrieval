# id: Q5
# group: C
# description: Looping over a dict of document frequencies fails.
# narrative: Iterating a dict yields only keys, and each key string is unpacked letter by letter. Grade 2: threads pointing to .items(). Grade 1: this error from split() or mismatched tuples.
# filename: idf.py
doc_freqs = {"tropical": 120990, "fish": 98552, "aquarium": 26480}
for term, df in doc_freqs:
    print(term, df)
