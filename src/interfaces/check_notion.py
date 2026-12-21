import asyncio
import os

from dotenv import load_dotenv

from ..integrations.notion import get_notion_client
from ..integrations.notion_stock import find_stock


async def main() -> None:
    load_dotenv()

    token = os.environ["NOTION_TOKEN"]
    client = get_notion_client(token)

    try:
        identity = await client.users.me()
        print("Connexion Notion réussie.")
        print("Nom :", identity.get("name"))
        print("Type :", identity["type"])
        print("ID :", identity["id"])

        stock = await find_stock(
            client=client,
            data_source_id=os.environ["NOTION_STOCK_DATA_SOURCE_ID"],
            ingredient="Farine T55",
        )

        print(stock)

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
