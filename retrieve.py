# retrieve.py - d17: find the top-k most relevant chunks for a question (NumPy version).
# Idea: embed the question, compare it with every chunk vector, keep the k best.

from sentence_transformers import SentenceTransformer
from rag_store import load_docs,chunk_docs
import numpy as np  # to use it for Dot product of vectors

# --- Runs ONCE when this file is imported (not on every question) ---
model= SentenceTransformer("all-MiniLM-L6-v2")  # same model for chunks AND questions
chunks= chunk_docs(load_docs("docs"))           # list of {"source", "chunk_id", "text"}
texts = [c["text"] for c in chunks]             # only the words, same order as chunks
# vectors shape = (9, 384): one row per chunk. normalize_embeddings=True makes every
# vector length 1, so cosine similarity = plain dot product.
vectors= model.encode(texts,normalize_embeddings=True) # they returned numpy array data type


def retrieve (question,k=3):
    """Return the k chunks most similar to `question`, best first."""
    # Question -> ONE vector, shape (384,). Must be normalized like the chunks.
    q=model.encode(question,normalize_embeddings=True)
    # (9, 384) @ (384,) -> (9,): one similarity score per chunk (higher = closer).
    score=  vectors @ q.T # @ stands for dot product  (cosine similarties)
    results= []
    # argsort = indexes from smallest to biggest score; [::-1] flips to biggest first;
    # [:k] keeps only the first k  -> indexes of the top-k chunks.
    top_idx=np.argsort(score)[::-1][:k] # the logic for sorting top k 
    for i in top_idx:
        # score[i] belongs to chunks[i] (same index = same chunk)
        results.append({"source":chunks[i]["source"],
                        "chunk_id":chunks[i]["chunk_id"],
                        "score":float(score[i]),   # float() = plain Python number
                        "text":chunks[i]["text"]})
    
    
    return results

if __name__== "__main__":
    # 4 real questions + 1 with no answer in the docs (pizza) to see how low scores go
    questions=["What is the alarm limit temperature?",
               "what  happens when calibration is expired ?",
               "what happens when sensor measure 88 %,  humididy ?",
               "what is allowed error for pressure calibration? ",
               "How do I bake a pizza?"]
    
    for q in questions:
        for i in retrieve(q,k=3):
            print(" ",i["source"], i["chunk_id"], round(i["score"], 2))
        print("***********")
        
