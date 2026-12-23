import asyncio
import json
import os

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from ..agent.graph import build_graph
from ..agent.llm import get_llm

from ..integrations.notion import get_notion_client
from ..tools.orders import (
    build_all_orders_tool,
    build_orders_tool,
    build_supplier_order_recovery_tool,
    build_supplier_order_tool,
)
from ..tools.stock import build_all_stocks_tool, build_stock_tool
from ..tools.product import build_all_products_tool, build_product_tool
from ..tools.profitability import build_profitability_tool
from ..tools.sales import build_all_sales_tool, build_sales_tool


async def main() -> None:
    load_dotenv()
    llm_provider = os.environ["LLM_PROVIDER"]
    llm_model = os.environ["LLM_MODEL"]

    token = os.environ["NOTION_TOKEN"]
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
    client = get_notion_client(token)

    try:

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
        graph = build_graph(
            llm,
            tools=[
                stock_tool,
                all_stocks_tool,
                product_tool,
                all_products_tool,
                profitability_tool,
                sales_tool,
                all_sales_tool,
                orders_tool,
                all_orders_tool,
                order_tool,
                order_recovery_tool,
            ],
        )

        config = {"configurable": {"thread_id": "madeleine-cli"}}
        previous_message_count = 0

        while True:
            message = input("Madeleine > ")

            if message == "/quit":
                break

            if message.strip() == "":
                continue

            result = await graph.ainvoke(
                {"messages": [HumanMessage(content=message)]},
                config=config,
            )

            # Ne pas recompter les messages des échanges précédents.
            turn_messages = result["messages"][previous_message_count:]
            previous_message_count = len(result["messages"])
            ai_messages = [
                msg for msg in turn_messages if isinstance(msg, AIMessage)
            ]

            for msg in turn_messages:
                if isinstance(msg, AIMessage):
                    for call in msg.tool_calls:
                        arguments = json.dumps(
                            call["args"], ensure_ascii=False
                        )
                        print(
                            f"[TOOL CALL] {call['name']} | id={call['id']} | "
                            f"args={arguments}"
                        )
                elif isinstance(msg, ToolMessage):
                    print(
                        f"[TOOL RESULT] {msg.name or 'outil'} | "
                        f"id={msg.tool_call_id} | résultat={msg.content}"
                    )

            response = result["messages"][-1]
            print(response.text)

            tool_call_count = sum(len(msg.tool_calls) for msg in ai_messages)
            print(
                f"[DEBUG] Appels LLM : {len(ai_messages)} | "
                f"Appels d'outils : {tool_call_count}"
            )
            usages = [
                msg.usage_metadata
                for msg in ai_messages
                if msg.usage_metadata is not None
            ]
            if usages:
                input_tokens = sum(usage["input_tokens"] for usage in usages)
                output_tokens = sum(usage["output_tokens"] for usage in usages)
                total_tokens = sum(usage["total_tokens"] for usage in usages)
                coverage = (
                    f" (partiel : {len(usages)}/{len(ai_messages)} "
                    "appels renseignés)"
                    if len(usages) < len(ai_messages)
                    else ""
                )
                print(
                    f"[TOKENS] Échange courant{coverage} | "
                    f"Entrée : {input_tokens} | Sortie : {output_tokens} | "
                    f"Total : {total_tokens}"
                )
            else:
                print("[TOKENS] Échange courant : métriques indisponibles.")
            # print("\n\n", result["messages"], "\n\n")

    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
