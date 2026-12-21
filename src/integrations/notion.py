from notion_client import AsyncClient


def get_notion_client(token: str) -> AsyncClient:

    token = token.strip()
    if token == "":
        raise ValueError("Empty Notion key")

    return AsyncClient(auth=token)
