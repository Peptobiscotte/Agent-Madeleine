from notion_client import AsyncClient


def get_notion_client(token: str) -> AsyncClient:

    token = token.strip()
    if token == "":
        raise ValueError("Empty Notion key")

    return AsyncClient(auth=token)


def page_title(page: dict, field: str) -> str:
    return "".join(
        part["plain_text"] for part in page["properties"][field]["title"]
    ).strip()


def prefer_exact_titles(pages: list[dict], field: str, name: str) -> list[dict]:
    """Narrow Notion substring results without hiding duplicate exact titles."""
    target = name.strip().casefold()
    exact = [page for page in pages if page_title(page, field).casefold() == target]
    return exact or pages
