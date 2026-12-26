# d20: compare two 'students' on the same questions:
#   baseline = LLM alone (answers from memory)   |   RAG = search our docs first, then answer.
# Flow: run_both (ask both, costs LLM quota) -> save JSON -> build_rows (score, free) -> save_table (markdown).
from ai_store import get_llm_response
import json
from rag_answer import answer_with_rag
def baseline_answer(question:str):
    # Baseline student: only the bare question, no chunks, no rules.
    return get_llm_response(question)

def run_both(helds):
    # Ask BOTH students every question; keep each answer next to the expected one.
    results=[]   # basket: one dict per question
    for r in helds:
        results.append({
            "id" : r["id"],
            "question": r["question"],
            "expected_answer":r["expected_answer"],
            "baseline_ans":get_llm_response(r["question"]),
            "rag_ans":answer_with_rag(r["question"])
        })
    
    return results

def is_correct(answer,context):
    # 'context' here is really the EXPECTED text. Small piece on the LEFT of 'in', big answer on the RIGHT.
    # .lower() on both sides so 'KPa' == 'kpa'. Quick filter only: can be fooled (e.g. row 16 lucky match, row 18 different words).
    return context.lower() in answer.lower()

def hit(rag_answer,expected_source):
    # Retrieval hit = is the right FILE NAME written in the RAG citation [file, chunk]? (a proxy, not the real search result)
    if expected_source is None:   # unanswerable question: no file to find
        return None
    return expected_source in rag_answer

def build_rows(results,testset):
    # Phone book: question id -> the file that SHOULD be found (only the testset knows it).
    source_by_id = {} #empty dict
    for r in testset:
        source_by_id[r["id"]]= r["expected_source"]
    rows=[]   # basket of score cards
    for i in results:   # one answer sheet at a time
        rows.append({
            "id":i["id"],
            "baseline_ok": is_correct(i["baseline_ans"],i["expected_answer"]),
            "rag_ok": is_correct(i["rag_ans"],i["expected_answer"]),
            "hit": hit(i["rag_ans"],source_by_id[i["id"]])
        })
    return rows

def summarize(rows):
    # Count how many rows each student got right. NOTE the return order: n, rag, base.
    n= len(rows)
    base= sum(1 for r in rows if r["baseline_ok"])
    rag= sum(1 for r in rows if r["rag_ok"])

    return n, rag,base

def save_table(rows, path):
    # Write the score cards as a markdown table (header + separator + one line per row).
    lines = ["| id | baseline | rag | hit |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['baseline_ok']} | {r['rag_ok']} | {r['hit']} |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

if __name__=="__main__":
    # Part 1 (commented out = no LLM calls): run both students and save compare_rag_results.json.
    # Part 2 (active): read the saved JSON, score it, print totals, save compare_table.md. Free to re-run.
    # with open("rag_testset.json",encoding="utf-8") as f:
    #     questions= json.load(f)
    #     helds=[r for r in questions if r["split"]=="held_out"]
    #     results= run_both(helds)

    #     with open ("compare_rag_results.json","w") as f:
    #         json.dump(results,f,indent=2)
    # print(is_correct("The limit is 450 kPa [x, 0]", "450 kPa")) 

    with open("rag_testset.json",encoding='utf-8') as f:
        testset=json.load(f)
    with open ("compare_rag_results.json",encoding='utf-8') as p:
        results= json.load(p)
    # for row in build_rows(results,testset):
    #     print(row)
    rows =build_rows(results,testset)
    n,rag,base = summarize(rows)
    print(f"baseline {base}/{n}   rag {rag}/{n}")
    save_table(rows, "compare_table.md")