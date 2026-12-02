.PHONY: test install seed cascade link

install:
	python -m pip install -e '.[test]'

test:
	python -m pytest

seed:
	python tools/build_seed.py

cascade: seed
	mkdir -p reports
	python tools/run_cascade.py data/documents.jsonl

link:
	python -m pytest tests/test_xling.py -q
