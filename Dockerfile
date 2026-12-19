FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY apps ./apps
COPY adapters ./adapters
COPY kb_docs ./kb_docs
COPY data ./data
COPY scripts ./scripts
RUN chown -R 1000:1000 /app
ENV CHROMA_PATH=/app/data/chroma
EXPOSE 8000
CMD ["uvicorn","apps.gateway.main:app","--host","0.0.0.0","--port","8000"]
