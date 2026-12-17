"""KB search over ChromaDB. Run scripts/ingest_kb.py first."""
import os, re, chromadb
from adapters.kb.embeddings import embed_text
def _collection():
    client = chromadb.PersistentClient(path=os.getenv("CHROMA_PATH","./data/chroma"))
    return client.get_or_create_collection("kb_docs")
async def kb_search(query: str, tenant_id: str, top_k: int=5):
    col = _collection()
    vec = embed_text(query)
    fetch_k = max(top_k * 3, top_k)
    res = col.query(query_embeddings=[vec], n_results=fetch_k, where={"tenant_id": tenant_id})
    ids = res.get("ids",[[]])[0]
    if not ids:
        res = col.query(query_embeddings=[vec], n_results=fetch_k)
        ids = res.get("ids",[[]])[0]
    docs=[]
    for i, d in enumerate(ids):
        meta = res["metadatas"][0][i] if res.get("metadatas") and res["metadatas"][0] else {}
        docs.append({"doc_id": d, "title": meta.get("title", d), "chunk": res["documents"][0][i], "source": meta.get("source","kb_docs")})
    terms = [t for t in re.split(r"[^a-z0-9]+", query.lower()) if len(t) > 2]
    def score(doc):
        hay = (doc["doc_id"] + " " + str(doc["title"])).lower()
        return sum(2 if t in hay else 0 for t in terms)
    docs = sorted(docs, key=score, reverse=True)[:top_k]
    return {"tenant_id": tenant_id, "query": query, "docs": docs, "count": len(docs)}
async def kb_get_doc(doc_id: str, tenant_id: str):
    col = _collection()
    res = col.get(ids=[doc_id])
    if not res.get("ids"): raise ValueError(f"KB doc not found: {doc_id}")
    return {"doc_id": doc_id, "title": res["metadatas"][0].get("title", doc_id), "content": res["documents"][0], "source": res["metadatas"][0].get("source","kb_docs")}
