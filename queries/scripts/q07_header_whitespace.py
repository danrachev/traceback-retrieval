# id: Q7
# group: D
# description: A column that exists in the CSV cannot be found.
# narrative: The header is "date , region, amount", so the column is actually 'date ' with a trailing space. Grade 2: threads on whitespace in column names (str.strip()). Grade 1: columns missing for other reasons.
# filename: clean.py
import pandas as pd
sales_df = pd.read_csv("fixtures/sales.csv")
daily = sales_df["date"].value_counts()
