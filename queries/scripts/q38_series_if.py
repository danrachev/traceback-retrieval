# id: Q38
# group: none
# description: Keeping only the high-scoring rows of a run fails.
# narrative: run_df["score"] > 0.5 is a whole Series of True/False values, and an if needs a single bool. Grade 2: threads on using a Series in if, and, or or (use boolean indexing, & and |, or .any()/.all()). Grade 1: the same message with a different underlying problem.
# filename: filter_runs.py
import pandas as pd
run_df = pd.DataFrame({"doc_id": [3, 8, 5], "score": [0.83, 0.41, 0.66]})
if run_df["score"] > 0.5:
    print(run_df)
