# d19: print the best retrieval score for each dev question (comments only).
from chroma_store import retrieve_chroma
import json

# Load the 20-row test set.
with open("rag_testset.json",encoding="utf-8 ")as f:
    rows=json.load(f)

    # Go through every row...
    for r in rows:
        # ...but skip the locked held_out rows: we only look at dev.
        if r["split"] != "dev":
            continue
        # Ask the search for the 3 best chunks (best first).
        res= retrieve_chroma(r["question"],k=3)
        # Score of the champion chunk = what the threshold guard sees.
        best_score= res[0]["score"]
        # Which file the champion chunk came from.
        top_source= res[0]["source"]
        # Print: id, answerable?, best score, source file.
        print(r['id'],r['answerable'],best_score,top_source)