"""Ingest kb_docs/*.md -> ChromaDB. Run once after unzip, and after any KB edit.
Usage: python scripts/ingest_kb.py [--tenant tenant-acme]
What it does: reads each .md, splits into ~800-char chunks, embeds, upserts with tenant_id + title.
Expected: 'Ingested N files, M chunks' and a ./data/chroma folder.
"""
import os, sys, glob, argparse, chromadb
from adapters.kb.embeddings import embed_text
p = argparse.ArgumentParser(); p.add_argument("--tenant", default="tenant-acme"); a = p.parse_args()
client = chromadb.PersistentClient(path=os.getenv("CHROMA_PATH","./data/chroma"))
col = client.get_or_create_collection("kb_docs")
files = sorted(glob.glob("kb_docs/*.md"))
total_chunks = 0
for path in files:
    text = open(path).read()
    title = text.splitlines()[0].lstrip("# ").strip() if text else os.path.basename(path)
    doc_id_base = os.path.basename(path)
    # chunk on ~800 chars, keep headings with chunk
    chunks = [text[i:i+800] for i in range(0, len(text), 800)] or [text]
    for ci, chunk in enumerate(chunks):
        doc_id = f"{doc_id_base}#chunk{ci}" if len(chunks) > 1 else doc_id_base
        col.upsert(ids=[doc_id], documents=[chunk], embeddings=[embed_text(chunk)],
                   metadatas=[{"title": title, "source": doc_id_base, "tenant_id": a.tenant, "chunk": ci}])
        total_chunks += 1
print(f"Ingested {len(files)} files, {total_chunks} chunks into ./data/chroma (tenant={a.tenant})")
print("Verify: python -c \"import chromadb; print(chromadb.PersistentClient(path='./data/chroma').get_collection('kb_docs').count())\"")
