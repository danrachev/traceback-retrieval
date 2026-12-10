# id: Q17
# group: G
# description: Printing a message with the number of results fails.
# narrative: count is an int and can't be joined to a string with +. Grade 2: threads on putting a number into a string (str(), f-strings, or format). Grade 1: this error from values that should have been numbers, like input() or file data.
# filename: report.py
results = ["doc_4", "doc_9", "doc_2"]
count = len(results)
print("found " + count + " results")
