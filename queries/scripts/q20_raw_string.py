# id: Q20
# group: H
# description: Finding a whole word with a regex fails even though the word is in the text.
# narrative: "\bfish\b" is not a raw string, so \b becomes a backspace character instead of a word boundary. Grade 2: threads on the missing r prefix in regex patterns (escape sequences like \b). Grade 1: this error from other patterns that don't match, such as re.match vs re.search.
# filename: find_terms.py
import re
text = "tropical fish care"
m = re.search("\bfish\b", text)
print(m.group())
