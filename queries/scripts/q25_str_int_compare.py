# id: Q25
# group: K
# description: Averaging the scores of the relevant documents fails.
# narrative: The filter compares the grades to the string "2", but the grades are ints, so nothing matches, the list is empty, and len() is 0. Grade 2: threads on a comparison between a string and a number that is never true. Grade 1: this error from other empty lists or zero values.
# filename: average.py
grades = {"doc_1": 2, "doc_2": 0, "doc_3": 2}
scores = {"doc_1": 0.9, "doc_2": 0.4, "doc_3": 0.7}
relevant = [scores[d] for d in grades if grades[d] == "2"]
print(sum(relevant) / len(relevant))
