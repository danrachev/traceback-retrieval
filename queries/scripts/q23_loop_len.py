# id: Q23
# group: J
# description: Looping over the positions of a document list fails.
# narrative: len(docs) is a number, and a for loop needs range(len(docs)) or the list itself. Grade 2: threads on for i in len(x) (use range or enumerate). Grade 1: this error from other places an int is used where a list is expected.
# filename: loop_docs.py
docs = ["fish tank", "dog food", "fish food"]
for i in len(docs):
    print(i, docs[i])
