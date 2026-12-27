import asyncio
import os
import sys

from dotenv import load_dotenv
from notion_client.errors import NotionClientErrorBase

from ..integrations.notion import get_notion_client


async def main() -> None:
    load_dotenv()

    databases = {
        key: value.strip()
        for key, value in os.environ.items()
        if key.startswith("NOTION_") and key.endswith("_DATABASE_ID")
    }
    if not databases:
        sys.exit("Aucune variable NOTION_*_DATABASE_ID trouvée.")

    client = get_notion_client(os.environ["NOTION_TOKEN"])
    failed = False
    try:
        for key, database_id in sorted(databases.items()):
            try:
                if not database_id:
                    raise ValueError("ID de base vide")
                database = await client.databases.retrieve(database_id=database_id)
                sources = database.get("data_sources", [])
                if len(sources) != 1:
                    raise ValueError(f"{len(sources)} sources trouvées, une seule attendue")
            except (NotionClientErrorBase, ValueError) as error:
                print(f"{key} : {error}", file=sys.stderr)
                failed = True
                continue

            prefix = key.removesuffix("_DATABASE_ID")
            print(f"{prefix}_DATA_SOURCE_ID={sources[0]['id']}")
    finally:
        await client.aclose()

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
