# id: Q39
# group: none
# description: Printing each document in a list fails.
# narrative: for doc in docs gives the items themselves, not positions, so docs[doc] indexes the list with a string. Grade 2: threads on using loop items as indexes (use the item directly, or enumerate). Grade 1: this error from JSON data that is a list instead of a dict.
# filename: print_docs.py
docs = ["fish tank", "dog food", "fish food"]
for doc in docs:
    print(docs[doc])
