from notion_client import AsyncClient
from langchain_core.tools import BaseTool

from ..integrations.notion_catalog import find_product, list_products
from .reads import read_tool


def build_product_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @read_tool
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


def build_all_products_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @read_tool
    async def get_all_products() -> list[dict]:
        """List all catalog products from Notion without filters.

        Use for the full catalog or questions spanning several products,
        such as products in a category, available products or margin
        comparisons. No arguments are needed. All result pages are retrieved,
        including products marked unavailable.

        Returns:
            Product records with product, selling_price_ttc and cost_price in
            euros, margin_percent as recorded in Notion, category, available,
            preparation_minutes and main_ingredients. Missing optional values
            are None, not zero. False means unavailable. An empty list means
            no product records were returned. No filtering, sorting or ranking
            is performed. A margin value of 68 means 68 percent.
        """
        return await list_products(client, data_source_id)

    return get_all_products
