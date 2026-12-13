.PHONY: install ingest run health test
install:
	pip install -r requirements.txt
ingest:
	python scripts/ingest_kb.py
run:
	python run.py
health:
	curl "http://localhost:8000/health"
test:
	python -m pytest -q
