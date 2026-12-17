from pathlib import Path


def load_docs(folder):
    docs=[] #lets make it list of dictionaries, dictionary is the best representation of cite [source, ID]
    for path in Path(folder).glob("*.txt"):
        text = path.read_text(encoding="utf-8")
        docs.append({"source":path.name ,"text":text}) # list of dictionrary which contain the name of text and its content as value
    return docs

def chunk_text(text,size,overlap):
    words=text.split() # list of words
    step = size-overlap
    chunks=[]
    for start in range (0,len(words),step):
        piece=words[start:start+size]
        chunks.append(" ".join(piece))
    return chunks

def chunk_docs(docs,size=100,overlap=20):
    all_chunks= []
    for doc in docs:
        pieces= chunk_text(doc["text"],size,overlap)
        for i,piece in enumerate(pieces):
            all_chunks.append( {"source": doc["source"],
                                "chunk_id":i,
                                "text":piece})

    return all_chunks




if __name__== "__main__":
    chunks= chunk_docs(load_docs("docs"))
    print(len(chunks))
    print(chunks[0]["source"], chunks[0]["chunk_id"])
    print(chunks[-1]["source"], chunks[-1]["chunk_id"])



