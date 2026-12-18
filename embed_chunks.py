from sentence_transformers import SentenceTransformer
from rag_store import load_docs,chunk_docs

model= SentenceTransformer("all-MiniLM-L6-v2")
chunks=chunk_docs(load_docs("docs"))
print(len(chunks))
texts=[c["text"] for c in chunks]
vectors=model.encode(texts)
print(vectors.shape)