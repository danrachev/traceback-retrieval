# id: Q15
# group: F
# description: Looking up the position of a word that is in the text fails.
# narrative: The index was built with split(), so the stored key is "fish." with the period still attached. Grade 2: threads on punctuation left on words after split() (strip punctuation or use a regex tokenizer). Grade 1: this error from keys that were never added or other causes.
# filename: lookup.py
text = "my aquarium has one fish."
index = {}
for pos, word in enumerate(text.split()):
    index[word] = pos
print(index["fish"])
