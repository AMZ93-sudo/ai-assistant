# d19: try thresholds on a split of the test set (comments only).
import json
from chroma_store import retrieve_chroma

# Load the test set.
with open ("rag_testset.json",encoding='utf-8') as f:
    rows=json.load(f)
    # dev=[r for r in rows if r['split'] == "dev"]
    # NOW pointing at held_out = the final exam. Use "dev" to tune; use "held_out" only once, at the end.
    dev=[r for r in rows if r['split'] == "held_out"]
    # Basket for each question's best score.
    scores=[]
    for i in dev:
        # Search once per question; remember the champion chunk score.
        res= retrieve_chroma(i["question"],k=3)
        scores.append(res[0]['score'])
    
    # try other thresholds
    # for t in [0.30, 0.35, 0.40, 0.45, 0.50]:
    # Try these thresholds (door-guard numbers): old guess vs new pick.
    for t in [0.30, 0.40]:
        correct = 0
        for q,score  in zip(dev,scores):
            # Did the guard let this question through to the LLM?
            passes = score >= t
            # Correct when the guard did the right thing: answerable->passes, unanswerable->blocked.
            if q["answerable"]== passes:
                correct +=1
        # Show: threshold, how many correct, out of how many.
        print(t,correct,"/",len(dev))
        



