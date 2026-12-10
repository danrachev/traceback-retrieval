# id: Q30
# group: M
# description: Reading a JSON config file fails.
# narrative: json.loads parses the string it is given, so it tries to parse the file name instead of the file's contents. Grade 2: threads on json.loads vs json.load (open the file first). Grade 1: this error from empty files or other bad input.
# filename: read_config.py
import json
config = json.loads("fixtures/config.json")
print(config["k1"])
