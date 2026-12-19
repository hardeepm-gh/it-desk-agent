FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ENV HF_HOME=/app/.cache
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
COPY apps ./apps
COPY adapters ./adapters
COPY kb_docs ./kb_docs
COPY data ./data
COPY scripts ./scripts
RUN chown -R 1000:1000 /app
ENV HF_HUB_OFFLINE=1
ENV CHROMA_PATH=/app/data/chroma
EXPOSE 8000
CMD ["uvicorn","apps.gateway.main:app","--host","0.0.0.0","--port","8000"]
