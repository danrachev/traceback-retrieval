# id: Q6
# group: C
# description: Parsing a line of a run file fails.
# narrative: The line has three comma-separated fields but only two variables. Grade 2: threads on split() returning extra parts (maxsplit, slicing, the csv module). Grade 1: dict iteration.
# filename: parse_run.py
line = "Q12,doc_3381,0.8342"
doc_id, score = line.split(",")
