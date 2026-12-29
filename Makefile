.PHONY: install run_cli run_notion_check run_ui test

install:
	uv python install 3.13
	uv sync --locked

run_cli:
	uv run python -m src.interfaces.cli

run_notion_check:
	uv run python -m src.interfaces.check_notion

run_ui:
	uv run python -m chainlit run src/interfaces/chainlit_app.py -w --headless --host 127.0.0.1 --port 8000

test:
	uv run pytest -q
