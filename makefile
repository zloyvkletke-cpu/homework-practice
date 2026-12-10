.PHONY: install test run clean

INPUT ?= input.txt
OUTPUT ?= output.toml

install:
	pip install -r requirements.txt

test:
	python -m pytest tests/ -v

run:
	python -m src.main -i $(INPUT) -o $(OUTPUT)

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache