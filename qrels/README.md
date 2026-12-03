# qrels/

Relevance judgments in TREC qrels format, one line per judged thread:

```
query_id 0 thread_id grade
```

Example: `Q2 0 7301110 2`. `thread_id` is the Stack Overflow question ID (the number in `stackoverflow.com/questions/<id>`); for an answer link, use its question's ID. Grades are 0, 1, or 2 (see the main README).
