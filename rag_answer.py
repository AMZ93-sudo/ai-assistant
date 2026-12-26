# RAG = Retrieval-Augmented Generation: search our docs first, then let the LLM answer from them.
# retrieve_chroma = the SEARCH step (d17). get_llm_response = the LLM call (d8).
from chroma_store import retrieve_chroma
from ai_store import get_llm_response

def build_context (chunks):
    # Turn the list of chunk dicts into ONE text block, one line per chunk,
    # each line starting with its label [source,chunk_id] so the LLM can cite it.
    lines=[]  # the basket: one finished line per chunk
    for c in chunks:
        line= f"[{c['source']},{c['chunk_id']}] {c['text']}"
        lines.append(line)

    return "\n".join(lines)  # glue the lines together, a new line between each

def build_prompt(question,context):
    # The 'exam paper': rules + context (the open book) + the question.
    # "ONLY" stops the model from answering from memory; the last rule gives it a safe way out.
    return ( 
        "Answer using ONLY the context below.\n"
        "Cite sources like [doc, chunk].\n"
        'If the context does not contain the answer, say "I don\'t know".\n'
        # d20: extra rule for 'looks related but the fact is missing' (e.g. TS-100 price scored 0.45, so the threshold can't stop it).
        'If the exact fact asked (like a price) is not written in the context, say "I don\'t know". Do not guess.\n\n'
        "Context:\n"
        + context + "\n\n"
        "Question: " + question
    )

def has_good_chunks (chunks,threshold=0.40):
    # The 'I don't know' gate. Chunks come best-first, so chunks[0] has the highest score.
    # d19: tuned on rag_testset.json (dev rows): 0.30 -> 12/14, 0.40 -> 13/14 (best); held-out 6/6. Re-check on d20 with better chunks.
    if not chunks:  # nothing found at all -> not good enough
        return False
    best = chunks[0]['score']
    return best >= threshold

def answer_with_rag(question):
    # The whole flow: retrieve -> gate -> build context -> build prompt -> ask the LLM.
    chunks= retrieve_chroma(question,k=3)
    if not has_good_chunks(chunks):
        return "I don't know"  # junk chunks: skip the LLM (no guessing, no tokens spent)
    context= build_context(chunks)
    prompt= build_prompt(question,context)
    return get_llm_response(prompt)
    
