from notion_client import AsyncClient
from langchain_core.tools import BaseTool

from ..integrations.notion_stock import find_stock, list_stocks
from .reads import read_tool


def build_stock_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @read_tool
    async def get_stock(ingredient: str) -> dict:
        """Look up an ingredient's stock and supplier details in Notion.

        Args:
            ingredient: Full or partial ingredient name, such as "sucre".

        Returns:
            Ingredient name, quantity, unit, alert threshold, supplier recorded
            on the ingredient's stock record, and last recorded delivery date.
            Also includes the unit price in euros per recorded unit.
            Missing supplier or delivery information is returned as None.
            Returns ingredient_not_found if no ingredient matches, or
            ambiguous_ingredient with candidate names
             if clarification is needed.
            These details describe the stock record,
             not supplier order history.
        """
        return await find_stock(client, data_source_id, ingredient)

    return get_stock


def build_all_stocks_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @read_tool
    async def get_all_stocks() -> list[dict]:
        """List all ingredient stock records from Notion without filters.

        Use for the full inventory or questions spanning several ingredients,
        such as which ingredients share a supplier or are below their alert
        threshold. No arguments are needed. All result pages are retrieved.

        Returns:
            A list of ingredient records with quantity, unit, threshold,
            supplier, last_delivery and unit_price in euros per recorded unit.
            Missing optional values are None, not zero. An empty list means
            no ingredient records were returned. No filtering, sorting or
            ranking is performed. Different units must not be compared
            numerically without conversion or clarification.
        """
        return await list_stocks(client, data_source_id)

    return get_all_stocks
