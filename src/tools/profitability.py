from langchain.tools import tool
from langchain_core.tools import BaseTool
from notion_client import AsyncClient

from ..integrations.notion_catalog import find_product
from ..services.profitability import calculate_profitability


def build_profitability_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:
    """Build a price simulation tool using the configured Notion catalog."""

    @tool
    async def simulate_profitability(
        product: str,
        new_price: float | None = None,
        price_delta: float | None = None,
        discount_percent: float | None = None,
        quantity: int | None = None,
    ) -> dict:
        """Simulate a product price change using its current Notion record.

        Use for hypothetical prices, increases in euros or discounts. Provide
        exactly one of new_price, price_delta and discount_percent. Use
        price_delta=0.10 for an increase of ten cents. Use price_delta=0 to
        examine the current price. Never invent a quantity or a price change.
        This tool cannot solve for a target margin percentage. Do not infer
        new_price from an assumed margin formula or claim a target is met.

        Args:
            product: Full or partial catalog product name, such as "baguette".
            new_price: New selling price TTC in euros, zero or greater.
            price_delta: Amount in euros added to the current selling price.
                Negative values decrease it. The final price must stay >= 0.
            discount_percent: Discount on the current price, from 0 to 100.
                A value of 10 means ten percent, not 0.10 percent.
            quantity: Positive integer number of units for total calculations.
                Leave None if unspecified; only per-unit results are returned.

        Returns:
            Product, currency, scenario, current_price_ttc,
            simulated_price_ttc, cost_price, current_unit_difference,
            simulated_unit_difference,
            unit_difference_change, quantity, current_total_difference,
            simulated_total_difference, total_difference_change,
            and assumptions.
            Monetary amounts are rounded to cents using ROUND_HALF_UP.
            Differences are price TTC minus recorded cost, whose tax basis is
            unknown. They are indicative, not net profit or the catalog's
            recorded margin percentage. Costs and volume are held unchanged;
            no impact on demand is predicted. Totals are None without quantity.
            Returns product_not_found, ambiguous_product with candidates,
            product_lookup_failed, or invalid_simulation when appropriate.
            Ask for clarification on ambiguity or invalid scenario arguments.
            This tool reads the catalog without modifying prices or other data.
        """
        product = product.strip()
        if not product:
            return {
                "error": "invalid_simulation",
                "message": "Précise le produit pour la simulation.",
            }

        try:
            product_data = await find_product(client, data_source_id, product)
        except Exception:
            return {
                "error": "product_lookup_failed",
                "message": "Impossible de lire le catalogue pour ce calcul.",
            }
        if product_data.get("error"):
            return product_data

        try:
            return calculate_profitability(
                product_data,
                new_price=new_price,
                price_delta=price_delta,
                discount_percent=discount_percent,
                quantity=quantity,
            )
        except ValueError as error:
            return {"error": "invalid_simulation", "message": str(error)}

    return simulate_profitability
