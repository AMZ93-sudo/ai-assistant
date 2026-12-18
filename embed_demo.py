from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "How hot can the sensor get?",
    "Operating temperature is up to 85 C",
    "I like pizza",
]

vectors=model.encode(sentences)
scores= model.similarity(vectors,vectors)
print(scores)
