# chroma_store.py - d17: store chunk vectors in Chroma (on disk) and search them.
# Chroma = a small vector database: it saves vectors AND finds the closest ones.

import chromadb
from sentence_transformers import SentenceTransformer
from rag_store import load_docs,chunk_docs

model=SentenceTransformer("all-MiniLM-L6-v2")      # loaded once, same model as retrieve.py
client= chromadb.PersistentClient(path="chroma_db")  # saves to the chroma_db/ folder (in .gitignore)
# A collection = one "shelf" of chunks. "hnsw" holds the settings of Chroma's fast
# search method; "space": "cosine" picks the distance ruler (default would be l2).
collection = client.get_or_create_collection(
    name = "sensor_data",
    configuration={"hnsw":{"space":"cosine"}},
)

def build_index():
    """Fill the shelf: load docs -> chunk -> embed -> collection.add. Run once."""
    chunks=chunk_docs(load_docs("docs"))
    texts=[c["text"] for c in chunks]
    vectors=model.encode(texts,normalize_embeddings=True)
    # add() takes 4 parallel lists; item i in each list describes the same chunk.
    # An id that already exists is ignored (no error), so re-running is safe.
    collection.add(
        ids=[f"{c['source']}# {c['chunk_id']}" for c in chunks],  # unique name per chunk
        embeddings=vectors.tolist(), # convert veccots numpy array into list
        documents= texts,                                         # the words (for the LLM later)
        metadatas=[{"source":c['source'],"chunk_id":c['chunk_id']} for c in chunks]  # for citations
    )

def retrieve_chroma(question,k=3):
    """Same job as retrieve() in retrieve.py, but Chroma does the scoring/sorting."""
    q=model.encode(question,normalize_embeddings=True)  # question -> vector, shape (384,)
    # [q.tolist()] = a LIST of questions (we ask only one). n_results = how many to return.
    res= collection.query([q.tolist()],n_results=k)
    # res is ONE dict; each key holds an outer list with ONE inner list per question.
    out=[] #result
    for i in range (len(res["ids"][0])): #[0] to address inner list which related to the only question
        # same position i in every inner list = the same chunk (best first)
        out.append({
            "source": res["metadatas"][0][i]["source"],
            "chunk_id":res["metadatas"][0][i]["chunk_id"],
            "score": 1 - res["distances"][0][i], # convert from distance to similarity
            "text":res["documents"][0][i],
        })
    return out



if __name__== "__main__":
   for r in retrieve_chroma("What is the alarm limit temperature?"): # r =3 
    print(r["source"], r["chunk_id"], round(r["score"], 2))
