from collections import Counter
from langchain_chroma import Chroma
from store import get_embeddings, repo_key
from RAG import ask

db = Chroma(persist_directory="data/chroma", embedding_function=get_embeddings())

data = db.get(include=["metadatas"])
print("TOTAL CHUNKS:", len(data["metadatas"]))
print("REPO METADATA COUNTS:", Counter(m.get("repo") for m in data["metadatas"]))
print("repo_key('devmate') =", repr(repo_key("devmate")))

r = ask(db, "devmate me indexing kese work karti hai", repo="devmate")
print("FILTERED SOURCES:", [(s["file"], s["start_line"]) for s in r["sources"]])
files = Counter(m.get("file_path") for m in data["metadatas"] if m.get("repo") == "devmate")
print("DEVMATE FILES:", files)