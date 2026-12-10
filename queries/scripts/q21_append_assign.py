# id: Q21
# group: I
# description: Building a list of matching documents fails on the second match.
# narrative: list.append() changes the list in place and returns None, so matches = matches.append(...) sets matches to None. Grade 2: threads on assigning the result of append (or another in-place method). Grade 1: this error from other None values, such as dict.get with a missing key.
# filename: collect.py
docs = {"doc_1": "fish tank", "doc_2": "dog food", "doc_3": "fish food"}
matches = []
for doc_id, text in docs.items():
    if "fish" in text:
        matches = matches.append(doc_id)
