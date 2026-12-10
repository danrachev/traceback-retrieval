# id: Q37
# group: none
# description: Calling search on a small index class fails.
# narrative: idx = Index without parentheses stores the class itself, so "fish" is passed as self and query is missing. Grade 2: threads on calling a method on the class instead of an instance (missing parentheses). Grade 1: this message from a function that really was called with too few arguments.
# filename: engine.py
class Index:
    def __init__(self):
        self.postings = {"fish": [1, 3]}

    def search(self, query):
        return self.postings.get(query, [])

idx = Index
print(idx.search("fish"))
