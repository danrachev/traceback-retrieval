# id: Q28
# group: L
# description: Scoring a query that has no terms in the index fails.
# narrative: total is only assigned inside the if, and no query term is in the index, so it is never set before the return. Grade 2: threads on a variable assigned only in a branch or loop that didn't run (set it before the loop). Grade 1: this error from changing a global inside a function.
# filename: score_query.py
weights = {"fish": 2.1, "tank": 1.4}

def score(query):
    for term in query.split():
        if term in weights:
            total = weights[term]
    return total

print(score("dog food"))
