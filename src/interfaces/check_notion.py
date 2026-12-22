import asyncio
import json
import os

from dotenv import load_dotenv

from ..integrations.notion import get_notion_client

from ..tools.stock import build_all_stocks_tool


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

        # database = await client.databases.retrieve(
        #     database_id=os.environ["NOTION_SALES_DATABASE_ID"]
        # )

        # for source in database["data_sources"]:
        #     pages = await async_collect_paginated_api(
        #         client.data_sources.query,
        #         data_source_id=source["id"],
        #     )

        #     print(pages[0])
        #     print(f"{source["id"]}")
        #     print("\n\n")
        #     for key, val in pages[0]["properties"].items():
        #         print(key)

        all_stocks_tool = build_all_stocks_tool(
            client=client,
            data_source_id=os.environ["NOTION_STOCK_DATA_SOURCE_ID"],
        )
        stocks = await all_stocks_tool.ainvoke({})
        print(json.dumps(stocks, ensure_ascii=False, indent=2))

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
