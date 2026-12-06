# id: Q10
# group: none
# description: numpy cannot be imported even though pip reported it as installed.
# narrative: pip installed numpy for a different Python than the one running the script. Grade 2: threads on mismatched interpreters (python -m pip install). Grade 1: numpy never installed at all.
# filename: bm25.py
# run_flags: -I -S
import numpy as np
