# id: Q13
# group: E
# description: Removing stopwords from a token list by index fails.
# narrative: Deleting items while looping over range(len(tokens)) shrinks the list, so the later indexes go past the end. Grade 2: threads on removing items from a list while looping over it (build a new list, e.g. with a list comprehension). Grade 1: this error from other causes.
# filename: preprocess.py
stopwords = {"the", "a", "of"}
tokens = ["the", "price", "of", "a", "tropical", "fish"]
for i in range(len(tokens)):
    if tokens[i] in stopwords:
        del tokens[i]
