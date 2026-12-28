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


async def test_daily_best_seller(agent, notion, sales, call_tool):
    """GIVEN two baguette rows smaller than a single croissant row
    WHEN asking for the daily best seller by quantity
    THEN the single-day query ranks the combined 80 baguettes first.
    """
    graph, model = agent
    date = "2026-02-12"
    notion.data_sources.query.return_value = sales_response(
        row for row in sales if row["date"] == date
    )
    model.ainvoke.side_effect = [
        call_tool("get_sales_summary", start_date=date, end_date=date,
                  sort_by="quantity", limit=1),
        AIMessage(content="Classement"),
    ]
    result = await graph.ainvoke(
        {"messages": [HumanMessage("Produit le plus vendu le 12 février ?")]},
        config={"configurable": {"thread_id": "daily"}},
    )
    assert notion.data_sources.query.call_args.kwargs["filter"]["date"] == {"equals": date}
    summary = json.loads(result["messages"][-2].content)
    assert summary["products"][0]["product"] == "Baguette tradition"
    assert summary["products"][0]["quantity"] == 80


async def test_february_rankings(agent, notion, sales, call_tool):
    """GIVEN the synthetic February benchmark and records outside the month
    WHEN ranking three products by revenue and then by units
    THEN the graph returns full-period shares, limited coverage and Q7 quantities.
    """
    graph, model = agent
    notion.data_sources.query.return_value = sales_response(sales)
    bounds = dict(start_date="2026-02-01", end_date="2026-02-28", limit=3)
    model.ainvoke.side_effect = [
        call_tool("get_sales_summary", **bounds), AIMessage(content="CA"),
        call_tool("get_sales_summary", sort_by="quantity", **bounds),
        AIMessage(content="Quantités"),
    ]
    config = {"configurable": {"thread_id": "february"}}
    first = await graph.ainvoke({"messages": [HumanMessage("CA de février ?")]}, config)
    summary = json.loads(first["messages"][-2].content)
    assert summary["total_revenue"] == 3809.70
    assert summary["first_recorded_date"] == "2026-02-02"
    assert summary["last_recorded_date"] == "2026-02-15"
    assert summary["days_with_records"] == 3
    assert [p["revenue_share_percent"] for p in summary["products"]] == [
        45.83, 22.86, 16.22,
    ]
    second = await graph.ainvoke({"messages": [HumanMessage("Et en volume ?")]}, config)
    ranking = json.loads(second["messages"][-2].content)
    assert [p["quantity"] for p in ranking["products"]] == [1343, 622, 412]
