# id: Q24
# group: J
# description: Merging document ids from two runs into one list fails.
# narrative: list.extend() expects an iterable, but each doc id is an int; append() adds a single item. Grade 2: threads on append vs extend. Grade 1: this error from looping over a number.
# filename: merge_runs.py
run_a = [12, 7, 33]
run_b = [7, 41]
all_ids = []
for doc_id in run_a + run_b:
    all_ids.extend(doc_id)
