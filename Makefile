.PHONY: test install

install:
	python -m pip install -e '.[test]'

test:
	python -m pytest
