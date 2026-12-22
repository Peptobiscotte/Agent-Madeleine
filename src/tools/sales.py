from langchain.tools import tool
from notion_client import AsyncClient
from langchain_core.tools import BaseTool

from ..integrations.notion_sales import find_sales, list_sales


def build_sales_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @tool
    async def get_sales(date: str) -> list[dict]:
        """List all recorded sales for one calendar date in Notion.

        Use for questions about sales on a specific date. Returns every
        product recorded on that date, retrieving all result pages. Prefer
        this tool over get_all_sales for any single-date question, including
        the best-selling product, product comparisons and daily revenue.
        Determine the best-selling product by summing sold_quantity per
        product, not by comparing revenue. For a period spanning several
        dates or the full history, use get_all_sales.

        Args:
            date: Calendar date in YYYY-MM-DD format, such as "2026-02-12".
                Project data dates are in 2026. When the user omits the year,
                use 2026 without asking; preserve any explicitly stated year.
                Resolve relative dates using a known reference date first.
                If that reference is unknown, ask for clarification.

        Returns:
            Sales records with product, sold_quantity, ca_euro (revenue in
            euros), date and day (optional, None when missing). Multiple
            records for the same product are possible. No totals, summaries
            or product filtering are computed. An empty list means no records
            were found for that date, not necessarily zero sales. A recorded
            quantity of zero is valid.

        Raises:
            ValueError: The date is empty, invalid or not in YYYY-MM-DD format,
                or a returned sales record is missing a required field.
        """
        return await find_sales(client, data_source_id, date)

    return get_sales


def build_all_sales_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @tool
    async def get_all_sales() -> list[dict]:
        """List all recorded sales from Notion without filters.

        Use for the full sales history or analysis spanning multiple dates.
        For a single known date, prefer get_sales, including comparisons
        across products or identifying the best-selling product that day.
        Project data dates are in 2026. Use 2026 when the user omits the year;
        do not fetch the full history merely to determine that year.
        No arguments are needed. All result pages are retrieved, including
        multiple records for the same product.

        Returns:
            Sales records with product, sold_quantity, ca_euro (revenue in
            euros), date as recorded in Notion, and day (optional, None when
            missing). No filtering, totals or summaries are computed.
            Use the dates actually present to describe available coverage.
            An empty list or a period with no records means data is missing,
            not necessarily zero sales. A recorded quantity of zero is valid.
        """
        return await list_sales(client, data_source_id)

    return get_all_sales
