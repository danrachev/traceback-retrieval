# id: Q22
# group: I
# description: Adding a document to a postings list in an inverted index fails.
# narrative: index.get(term) returns None for a term that isn't in the index yet. Grade 2: threads on creating the list first (setdefault, defaultdict, or checking the key). Grade 1: this error from assigning the result of append.
# filename: build_index.py
docs = {1: "fish tank", 2: "fish food"}
index = {}
for doc_id, text in docs.items():
    for term in text.split():
        index.get(term).append(doc_id)
