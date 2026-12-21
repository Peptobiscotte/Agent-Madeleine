from langchain.tools import tool


@tool
def get_stock(ingredient: str) -> dict:
    """Get the current stock and alert threshold of an ingredient."""

    stocks = {
        "beurre": {
            "quantity": 12,
            "unit": "kg",
            "threshold": 5
        },
        "farine": {
            "quantity": 20,
            "unit": "kg",
            "threshold": 30
        },
        "sucre": {
            "quantity": 8,
            "unit": "kg",
            "threshold": 3
        }
    }

    return stocks.get(
        ingredient.lower().strip(),
        {"error": "Ingredient not found"}
    )
