from langchain.tools import tool
from notion_client import AsyncClient
from langchain_core.tools import BaseTool

from ..integrations.notion_stock import find_stock


def build_stock_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @tool
    async def get_stock(ingredient: str) -> dict:
        """Look up an ingredient's stock and supplier details in Notion.

        Args:
            ingredient: Full or partial ingredient name, such as "sucre".

        Returns:
            Ingredient name, quantity, unit, alert threshold, supplier recorded
            on the ingredient's stock record, and last recorded delivery date.
            Missing supplier or delivery information is returned as None.
            Returns ingredient_not_found if no ingredient matches, or
            ambiguous_ingredient with candidate names
             if clarification is needed.
            These details describe the stock record,
             not supplier order history.
        """
        return await find_stock(client, data_source_id, ingredient)

    return get_stock
