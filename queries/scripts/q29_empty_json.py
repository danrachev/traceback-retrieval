# id: Q29
# group: M
# description: Loading a saved cache of query results fails.
# narrative: The cache file is empty (it was created but nothing was written to it), so there is no JSON to parse. Grade 2: threads on json.load failing on an empty file. Grade 1: this error from passing a file name to json.loads, reading the file twice, or other bad input.
# filename: load_cache.py
import json
with open("fixtures/cache.json") as f:
    cache = json.load(f)
