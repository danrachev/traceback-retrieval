# id: Q32
# group: none
# description: Turning document ids into labels fails.
# narrative: str was assigned a string earlier, which hides the built-in str(). Grade 2: threads on a variable named after a built-in (str, list, sum, ...). Grade 1: the same message with a different underlying problem.
# filename: labels.py
str = "doc_"
for doc_id in [4, 9, 2]:
    label = str + str(doc_id)
    print(label)
