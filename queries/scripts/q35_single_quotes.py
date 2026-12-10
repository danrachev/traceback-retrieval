# id: Q35
# group: none
# description: Parsing BM25 settings stored as a JSON string fails.
# narrative: The string uses single quotes, which JSON doesn't allow (it is really a printed Python dict). Grade 2: threads on single quotes in JSON (use double quotes, json.dumps, or ast.literal_eval). Grade 1: the same message from other syntax problems, such as trailing commas.
# filename: settings.py
import json
settings = "{'k1': 1.2, 'b': 0.75}"
params = json.loads(settings)
