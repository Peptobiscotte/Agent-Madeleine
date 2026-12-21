.PHONY: install run_cli

install:
	uv sync

run_cli:
	uv run python -m src.interfaces.cli

run_notion_check:
	uv run python -m src.interfaces.check_notion