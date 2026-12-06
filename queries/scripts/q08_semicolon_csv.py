# id: Q8
# group: D
# description: A column that exists in a European-format CSV cannot be found.
# narrative: The file uses semicolons, so read_csv loads the whole header as one column. Grade 2: threads on a wrong delimiter (sep=';'). Grade 1: whitespace in headers.
# filename: summary.py
import pandas as pd
sales_df = pd.read_csv("fixtures/sales_eu.csv")
daily = sales_df["date"].value_counts()
