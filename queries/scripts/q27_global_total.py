# id: Q27
# group: L
# description: A function that keeps a running total of retrieved documents fails.
# narrative: total is assigned inside the function (total += n), so Python treats it as a local variable. Grade 2: threads on changing a global variable inside a function (the global statement, or passing the value in and returning it). Grade 1: this error from a variable that is only set inside an if or a loop.
# filename: stats.py
total = 0

def add_results(n):
    total += n

add_results(5)
print(total)
