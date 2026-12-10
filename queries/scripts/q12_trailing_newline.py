# id: Q12
# group: E
# description: Reading the grade from each line of a judgments string fails.
# narrative: The text ends with a newline, so split("\n") gives an empty last line, and splitting that on commas gives only one field. Grade 2: threads on empty or blank lines at the end of a file or string (strip() first, or skip empty lines). Grade 1: this error from loop bounds or other causes.
# filename: read_qrels.py
text = "doc_1,2\ndoc_2,0\ndoc_3,1\n"
for line in text.split("\n"):
    grade = line.split(",")[1]
    print(grade)
