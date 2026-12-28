import pytest

from src.integrations.notion_catalog import find_product
from src.tools.orders import build_supplier_order_tool
from src.tools.profitability import build_profitability_tool
from src.tools.stock import build_stock_tool


def pages(field, names, properties):
    return {
        "has_more": False,
        "next_cursor": None,
        "results": [
            {"properties": {field: {"title": [{"plain_text": name}]}, **properties}}
            for name in names
        ],
    }


async def test_exact_product_simulation(notion):
    """GIVEN a Baguette and a Baguette tradition
    WHEN simulating a price for the exact name with mixed case and spaces
    THEN the calculation uses the Baguette record.
    """
    notion.data_sources.query.return_value = pages("Produit", ["Baguette tradition", " Baguette "], {
        "Prix de vente TTC (€)": {"number": 1.10},
        "Coût de revient (€)": {"number": 0.30},
        "Marge (%)": {"formula": {"type": "number", "number": 73}},
        "Disponible": {"checkbox": True},
    })
    tool = build_profitability_tool(notion, "catalog")
    result = await tool.ainvoke({"product": " BAGuette ", "price_delta": 0.10})
    assert result["product"] == "Baguette"
    assert result["simulated_price_ttc"] == 1.20


@pytest.mark.parametrize(("query", "names"), [
    ("bag", ["Baguette", "Baguette tradition"]),
    ("Baguette", ["Baguette", "BAGUETTE"]),
])
async def test_ambiguous_products(notion, query, names):
    """GIVEN multiple partial matches or duplicate exact names
    WHEN looking up a catalog product
    THEN the caller receives the candidates for clarification.
    """
    notion.data_sources.query.return_value = pages("Produit", names, {})
    result = await find_product(notion, "catalog", query)
    assert result["error"] == "ambiguous_product"
    assert result["candidates"] == names


async def test_exact_stock_match_is_read_only(notion):
    """GIVEN two matching stocks including an exact match
    WHEN reading stock and attempting an order for that name
    THEN only the read resolves and no supplier order is sent or saved.
    """
    notion.data_sources.query.return_value = pages("Ingrédient", ["Beurre", "Beurre AOP"], {
        "Quantité en stock": {"number": 6},
        "Unité": {"select": {"name": "kg"}},
        "Seuil alerte": {"number": 10},
        "Fournisseur": {"select": {"name": "Laiterie"}},
        "Email fournisseur": {"email": "demo@example.org"},
    })
    read = build_stock_tool(notion, "stock")
    order = build_supplier_order_tool(notion, "stock", "orders", "me@example.org", {}, {})
    stock = await read.ainvoke({"ingredient": "Beurre"})
    result = await order.ainvoke({"ingredient": "Beurre", "quantity": 5, "unit": "kg"})
    assert stock["ingredient"] == "Beurre"
    assert result["error"] == "ambiguous_ingredient"
    assert result["email_sent"] is result["notion_saved"] is False
