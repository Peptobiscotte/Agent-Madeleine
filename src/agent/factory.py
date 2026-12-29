import os

from notion_client import AsyncClient

from ..tools.orders import (
    build_all_orders_tool,
    build_orders_tool,
    build_supplier_order_recovery_tool,
    build_supplier_order_tool,
)
from ..tools.product import build_all_products_tool, build_product_tool
from ..tools.profitability import build_profitability_tool
from ..tools.sales import (
    build_all_sales_tool,
    build_sales_summary_tool,
    build_sales_tool,
)
from ..tools.stock import build_all_stocks_tool, build_stock_tool
from .graph import build_graph
from .llm import get_llm


def build_agent(client: AsyncClient):
    """Build the agent graph and its tools for one conversation.

    The caller loads the environment and owns the Notion client's lifetime.
    Pending orders and conversation memory are private to each built agent.
    Building an agent does not invoke the model or any of its tools.
    """
    llm_provider = os.environ["LLM_PROVIDER"]
    llm_model = os.environ["LLM_MODEL"]
    stock_source_id = os.environ["NOTION_STOCK_DATA_SOURCE_ID"]
    product_source_id = os.environ["NOTION_CATALOG_DATA_SOURCE_ID"]
    sales_source_id = os.environ["NOTION_SALES_DATA_SOURCE_ID"]
    order_source_id = os.environ["NOTION_ORDER_DATA_SOURCE_ID"]
    sender = os.environ["SMTP_FROM"]
    smtp_config = {
        "host": os.environ["SMTP_HOST"],
        "port": int(os.environ["SMTP_PORT"]),
        "username": os.environ["SMTP_USERNAME"],
        "password": os.environ["SMTP_PASSWORD"],
    }
    pending_orders: dict[str, dict] = {}

    stock_tool = build_stock_tool(
        client=client,
        data_source_id=stock_source_id,
    )
    all_stocks_tool = build_all_stocks_tool(
        client=client,
        data_source_id=stock_source_id,
    )
    product_tool = build_product_tool(
        client=client,
        data_source_id=product_source_id,
    )
    all_products_tool = build_all_products_tool(
        client=client,
        data_source_id=product_source_id,
    )
    profitability_tool = build_profitability_tool(
        client=client,
        data_source_id=product_source_id,
    )
    sales_tool = build_sales_tool(
        client=client,
        data_source_id=sales_source_id,
    )
    all_sales_tool = build_all_sales_tool(
        client=client,
        data_source_id=sales_source_id,
    )
    orders_tool = build_orders_tool(
        client=client,
        data_source_id=order_source_id,
    )
    all_orders_tool = build_all_orders_tool(
        client=client,
        data_source_id=order_source_id,
    )
    order_tool = build_supplier_order_tool(
        client=client,
        stock_data_source_id=stock_source_id,
        order_data_source_id=order_source_id,
        sender=sender,
        smtp_config=smtp_config,
        pending_orders=pending_orders,
    )
    order_recovery_tool = build_supplier_order_recovery_tool(
        client=client,
        order_data_source_id=order_source_id,
        pending_orders=pending_orders,
    )

    llm = get_llm(llm_provider, llm_model)
    return build_graph(
        llm,
        tools=[
            stock_tool,
            all_stocks_tool,
            product_tool,
            all_products_tool,
            profitability_tool,
            build_sales_summary_tool(client, sales_source_id),
            sales_tool,
            all_sales_tool,
            orders_tool,
            all_orders_tool,
            order_tool,
            order_recovery_tool,
        ],
    )
