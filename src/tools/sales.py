from typing import Literal

from langchain.tools import tool
from notion_client import AsyncClient
from langchain_core.tools import BaseTool

from ..integrations.notion_sales import find_sales, list_sales
from ..services.sales import SalesQuery, summarize_sales


def build_sales_summary_tool(client: AsyncClient, data_source_id: str) -> BaseTool:
    @tool
    async def get_sales_summary(
        start_date: str | None = None,
        end_date: str | None = None,
        sort_by: Literal["revenue", "quantity"] = "revenue",
        limit: int | None = None,
    ) -> dict:
        """Calculate recorded sales totals, per-product rankings and revenue shares.

        Use for any sales analysis. Dates are inclusive YYYY-MM-DD. Omit bounds
        for all history or set both to the same date for one day. Rank by
        quantity for best sellers, revenue for turnover. A positive limit
        includes ties. Totals and shares always cover every matching record.
        Revenue is in euros. Report observed dates and days with records.
        No records means unknown sales. Zero revenue has undefined shares.
        """
        query = SalesQuery(start_date, end_date, sort_by, limit)
        if start_date and start_date == end_date:
            rows = await find_sales(client, data_source_id, start_date)
        else:
            rows = await list_sales(client, data_source_id)
        return summarize_sales(rows, query)

    return get_sales_summary


def build_sales_tool(
    client: AsyncClient,
    data_source_id: str,
) -> BaseTool:

    @tool
    async def get_sales(date: str) -> list[dict]:
        """List all recorded sales for one calendar date in Notion.

        Only for explicit requests for individual rows. For totals,
        comparisons and best sellers use get_sales_summary instead.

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

        Only for explicit requests for detailed rows across dates.
        Use get_sales_summary for analysis, including whole-history rankings.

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
