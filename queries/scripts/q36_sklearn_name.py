# id: Q36
# group: none
# description: Importing a TF-IDF vectorizer fails after trying to install it with pip install sklearn.
# narrative: The package is published as scikit-learn, not sklearn, so the install didn't work. Grade 2: threads saying to pip install scikit-learn. Grade 1: this error from installing into a different Python.
# filename: vectorize.py
# run_flags: -I -S
from sklearn.feature_extraction.text import TfidfVectorizer
