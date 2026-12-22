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
        # identity = await client.users.me()
        # print("Connexion Notion réussie.")
        # print("Nom :", identity.get("name"))
        # print("Type :", identity["type"])
        # print("ID :", identity["id"], "\n")

        res = await find_stock(
            client, os.environ["NOTION_STOCK_DATA_SOURCE_ID"], "beurre"
        )
        print(res)

        # database = await client.databases.retrieve(
        #     database_id=os.environ["NOTION_ORDER_DATABASE_ID"],
        # )

        # for source in database["data_sources"]:
        #     source_id = source["id"]
        #     print("Source :", source["name"])
        #     print("Source ID :", source_id)

        #     # Structure de la table, même si elle est vide.
        #     schema = await client.data_sources.retrieve(
        #         data_source_id=source_id,
        #     )
        #     print(json.dumps(
        #         schema["properties"],
        #         ensure_ascii=False,
        #         indent=2,
        #     ))

        #     # Une ligne d'exemple au maximum.
        #     response = await client.data_sources.query(
        #         data_source_id=source_id,
        #         page_size=1,
        #     )
        #     print(json.dumps(
        #         response["results"],
        #         ensure_ascii=False,
        #         indent=2,
        #     ))

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
