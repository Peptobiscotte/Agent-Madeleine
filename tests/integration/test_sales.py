import json

from langchain_core.messages import AIMessage, HumanMessage


def sales_response(rows):
    return {
        "has_more": False,
        "next_cursor": None,
        "results": [
            {"properties": {
                "Date": {"date": {"start": row["date"]}},
                "Produit": {"select": {"name": row["product"]}},
                "Quantité vendue": {"number": row["sold_quantity"]},
                "CA (€)": {"number": row["ca_euro"]},
            }}
            for row in rows
        ],
    }


async def test_daily_details(agent, notion, sales, call_tool):
    """GIVEN several sales of the same product on one day
    WHEN the agent requests the individual rows
    THEN the dated Notion query preserves every entry in the tool result.
    """
    graph, model = agent
    date = "2026-02-12"
    notion.data_sources.query.return_value = sales_response(
        row for row in sales if row["date"] == date
    )
    model.ainvoke.side_effect = [
        call_tool("get_sales", date=date), AIMessage(content="Détail des ventes"),
    ]
    result = await graph.ainvoke(
        {"messages": [HumanMessage("Détaille les ventes du 12 février.")]},
        config={"configurable": {"thread_id": "sales"}},
    )
    query = notion.data_sources.query.call_args.kwargs
    assert query["filter"]["date"] == {"equals": date}
    rows = json.loads(result["messages"][-2].content)
    assert [row["sold_quantity"] for row in rows] == [40, 60, 40]
