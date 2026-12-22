import asyncio
import os

from dotenv import load_dotenv

from ..integrations.notion import get_notion_client
from ..integrations.notion_catalog import find_product


async def main() -> None:
    load_dotenv()

    token = os.environ["NOTION_TOKEN"]
    client = get_notion_client(token)

    try:
        identity = await client.users.me()
        print("Connexion Notion réussie.")
        print("Nom :", identity.get("name"))
        print("Type :", identity["type"])
        print("ID :", identity["id"], "\n")

        database = await client.databases.retrieve(
            database_id=os.environ["NOTION_CATALOG_DATABASE_ID"]
        )

        for source in database["data_sources"]:
            print(await find_product(client, source["id"], "Pain complet"))

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
