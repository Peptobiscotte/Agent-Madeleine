import asyncio
import os

from dotenv import load_dotenv

from ..integrations.notion import get_notion_client

from ..integrations.notion_sales import find_sales


async def main() -> None:
    load_dotenv()

    token = os.environ["NOTION_TOKEN"]
    client = get_notion_client(token)

    try:
        # identity = await client.users.me()
        # print("Connexion Notion réussie.")
        # print("Nom :", identity.get("name"))
        # print("Type :", identity["type"])
        # print("ID :", identity["id"], "\n")

        # res = await list_sales(
        #     client, os.environ["NOTION_SALES_DATA_SOURCE_ID"],
        # )
        # for sale in res:
        #     print(sale, "\n")

        print(await find_sales(
            client,
            os.environ["NOTION_SALES_DATA_SOURCE_ID"],
            "2026-02-12",
        ))

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
