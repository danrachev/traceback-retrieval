# id: Q11
# group: E
# description: Computing the gap between each score and the next one in a ranked list fails.
# narrative: The loop runs to the last index and then reads scores[i + 1], which is one past the end. Grade 2: threads on reading i + 1 (or i - 1) at the edge of a loop, fixed with range(len(x) - 1) or zip. Grade 1: this error from other causes, such as blank lines or deleting items in a loop.
# filename: score_report.py
scores = [0.91, 0.66, 0.42, 0.17]
for i in range(len(scores)):
    gap = scores[i] - scores[i + 1]
    print(round(gap, 2))
