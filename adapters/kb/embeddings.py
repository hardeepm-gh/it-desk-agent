"""Embeddings: sentence-transformers if available, else deterministic hash fallback (lab)."""
import hashlib
_model = None
def embed_text(text: str):
    global _model
    try:
        if _model is None:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        return _model.encode([text])[0].tolist()
    except Exception:
        out=[]
        seed=text.encode()
        while len(out)<384:
            seed=hashlib.sha256(seed).digest()
            out.extend(b/255.0 for b in seed)
        return out[:384]
