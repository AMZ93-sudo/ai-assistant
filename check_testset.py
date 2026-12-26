# d19: quick sanity check of rag_testset.json (comments only).
import json
# Open the test file (a JSON "lunchbox" of 20 question rows).
with open("rag_testset.json",encoding="utf-8 ")as f:
    # json.load turns the text into a Python list of dicts.
    rows=json.load(f)
    # Sanity check: how many rows did we load?
    print(len(rows),"rows")
    for i in rows:
        # One line per row: id, answerable?, question.
        print(i["id"],i["answerable"],i["question"])



