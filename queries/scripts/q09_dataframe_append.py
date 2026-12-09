# id: Q9
# group: none
# description: Adding a row to a postings DataFrame fails after upgrading pandas.
# narrative: DataFrame.append was removed in pandas 2.0. Grade 2: threads explaining the removal, or showing pd.concat for adding rows. Grade 1: the same message with a different underlying problem.
# filename: index.py
import pandas as pd
postings_df = pd.DataFrame(columns=["term", "doc_id", "tf"])
row = {"term": "fish", "doc_id": 7, "tf": 3}
postings_df = postings_df.append(row, ignore_index=True)
