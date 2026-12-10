# id: Q18
# group: G
# description: Adding one to a term frequency read with the csv module fails.
# narrative: csv.DictReader gives every value as a string, so row["tf"] is "3", not 3. Grade 2: threads on values from csv files or input() being strings that need int(). Grade 1: this error from building a message string with a number.
# filename: update_tf.py
import csv
lines = ["term,tf", "fish,3", "tank,1"]
for row in csv.DictReader(lines):
    row["tf"] = row["tf"] + 1
