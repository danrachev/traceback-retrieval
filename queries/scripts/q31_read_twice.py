# id: Q31
# group: M
# description: Loading results from a JSON file after printing its contents fails.
# narrative: f.read() already moved to the end of the file, so json.load(f) reads an empty string. Grade 2: threads on reading a file twice (f.seek(0), or json.loads on the text already read). Grade 1: this error from empty files or passing a file name to json.loads.
# filename: parse_json.py
import json
with open("fixtures/results.json") as f:
    print(f.read())
    results = json.load(f)
