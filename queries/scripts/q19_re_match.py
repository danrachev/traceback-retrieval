# id: Q19
# group: H
# description: Pulling a document id out of a log line with a regex fails.
# narrative: re.match only matches at the start of the string, and the line starts with "retrieved". Grade 2: threads on re.match vs re.search. Grade 1: this error from other patterns that don't match.
# filename: extract_ids.py
import re
line = "retrieved doc_3381 with score 0.83"
m = re.match(r"doc_\d+", line)
print(m.group())
