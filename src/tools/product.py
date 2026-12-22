from langchain.tools import tool
from notion_client import AsyncClient
from langchain_core.tools import BaseTool

from ..integrations.notion_catalog import find_product


def build_product_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @tool
    async def get_product(product: str) -> dict:
        """Look up a product's catalog details in Notion.

        Args:
            product: Full or partial product name, such as "Pain complet".

        Returns:
            Product name, selling price including tax and cost price in euros,
            recorded margin in percent, category, availability, preparation
            time in minutes and main ingredients. Missing optional fields
            are returned as None. Returns product_not_found if no product
            matches, or ambiguous_product with candidate names when
            clarification is needed.
        """
        return await find_product(client, data_source_id, product)

    return get_product
