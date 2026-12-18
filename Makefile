.PHONY: install run_cli

install:
	uv sync

run_cli:
	uv run python -m src.interfaces.cli
