# id: Q3
# group: B
# description: pandas cannot read a CSV exported as UTF-16.
# narrative: The CSV is UTF-16 (it starts with the byte-order mark 0xFF 0xFE), so read_csv needs encoding='utf-16'. Grade 2: threads identifying UTF-16 or a BOM. Grade 1: this error from binary files or other encodings.
# filename: load_data.py
import pandas as pd
survey_df = pd.read_csv("fixtures/survey.csv")
print(survey_df.head())
