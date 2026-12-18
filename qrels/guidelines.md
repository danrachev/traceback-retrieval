# Judging guidelines

These rules are for grading each query-thread pair in the judging sheet.

## Before grading a query

Open data/judging/queries_for_judges.md and read the query's traceback, context, and narrative. The narrative states the actual cause of the error. Grade every thread against that cause, not against the error message alone.

The grade 1 and grade 2 lines in a narrative are examples. Any thread with the same error and a different cause is at least a 1, and any working fix for the same cause counts toward a 2, not only the fix the narrative names.

## Grades

2: the thread addresses the query's actual cause, and a student with this error could fix their code from it.

1: the thread is about the same error, but it doesn't give a working fix for this query's cause. Usually the cause is different, but this also covers threads with the right cause and no working answer.

0: anything that isn't a 2 or a 1: a different error with a different cause, a different problem, or a thread that only mentions the error in passing.

## Same error

Same error means the same exception type and message, where only the specific values may differ: the byte and its position, the key, or the expected count. Python 2's wording of the same message also counts. Names in the message (variable, function, or argument names) may also differ, and older Python 3 wordings of the same error count too, such as "local variable 'total' referenced before assignment". For AttributeError and ModuleNotFoundError, the object, attribute, and module name must match exactly. Anything else, such as "not enough values to unpack" or "invalid continuation byte", is a different error.

## How to grade a thread

Read the question, then skim the answers, starting with the accepted one. Grade the thread by its best answer: if any answer clearly gives the right cause and fix, it's a 2, even if other answers are wrong.

Only the question and the answers count. Comments don't, and neither do the titles listed in the "already has answers here" banner, even when they name the cause. Don't follow links to other pages.

If you're unsure whether the cause is the same, ask: would this thread's fix, applied to the query's context code, make it work as intended? If yes, it's a 2.

Spend at most about 3 minutes on a thread. If you're still unsure, pick the grade you lean toward and write "unsure" in the notes column.

## Edge cases

Several causes in one thread: if an answer names the query's cause and how to fix it, even as one item in a list, it's a 2. If none does, it's a 1 when the error is the same and a 0 otherwise.

Question matches, answers don't help: if the question has the same cause as the query but no answer identifies it or gives a working fix, it's a 1.

Cause without the error: if a thread explains the exact cause (for example, that list.sort() returns None) but never shows the query's error, it's still a 2, as long as a student could fix their code from it.

Same message, different cause: a 1, not a 0. The 1 grade exists for exactly these threads.

Workarounds: a workaround that only makes the error go away (catching the exception, errors='ignore', trying encodings until one doesn't fail) isn't a fix unless it names this cause. An answer that only shows how to look for the cause, like printing df.columns, isn't a fix either. A list of things to try counts only if it says how to tell which one applies.

Different library or setting, same cause: if the cause and the fix carry over (for example, a whitespace-in-header problem shown with Excel instead of CSV), it's a 2.

Old versions: a Python 2 or old-pandas thread is fine if the cause and fix still apply today. If its only fix needs the old version (for example, a Python 2-only call or df.append), it's a 1.

Deleted threads: if the live page is deleted, grade it from its copy in the collection (data/threads.parquet), since that is the text the systems searched.

## Shared queries

For Q1-Q10 we both grade every row on our own. Don't discuss grades until both of us are done and the agreement has been computed. After that, we talk through the disagreements and agree on one grade for each. If the discussion changes or adds a rule, update this file before grading the remaining queries.

## Practical

Grade in your own copy of the sheet, never in data/judging/judging_sheet.csv, which gets overwritten.

Grades are whole numbers only: 0, 1, or 2.

Use the notes column for anything worth discussing later, like "unsure", "covers two causes", or "deleted, graded from collection".
