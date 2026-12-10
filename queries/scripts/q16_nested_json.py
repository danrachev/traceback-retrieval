# id: Q16
# group: F
# description: Reading a count from a parsed JSON response fails.
# narrative: The key is nested under "results", not at the top level of the dict. Grade 2: threads on reaching keys inside nested JSON or dicts (data["results"]["fish"]). Grade 1: this error from keys missing for other reasons.
# filename: load_results.py
import json
response = '{"query": "fish", "results": {"fish": 42, "tank": 17}}'
data = json.loads(response)
print(data["fish"])
