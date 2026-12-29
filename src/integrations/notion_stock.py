from notion_client import AsyncClient
from notion_client.helpers import async_collect_paginated_api

from ..validation import InvalidQuery
from .notion import page_title, prefer_exact_titles


def parse_stock_page(page: dict) -> dict:
    """
    Convert a Notion stock page,
     preserving missing optional values as None.
    """
    props = page["properties"]

    ingredient = page_title(page, "Ingrédient")
    if not ingredient:
        raise ValueError("Nom d'ingrédient manquant.")

    quantity = props["Quantité en stock"]["number"]
    if quantity is None:
        raise ValueError(f"Quantité en stock manquante pour {ingredient}.")

    unit_selection = props["Unité"]["select"]
    if unit_selection is None or not unit_selection.get("name"):
        raise ValueError(f"Unité manquante pour {ingredient}.")
    unit = unit_selection["name"]

    thresh = props["Seuil alerte"]["number"]
    if thresh is None:
        raise ValueError(f"Seuil d'alerte manquant pour {ingredient}.")

    supplier_selection = props.get("Fournisseur", {}).get("select")
    supplier = supplier_selection.get("name") if supplier_selection else None

    delivery = props.get("Dernière livraison", {}).get("date")
    last_delivery = delivery.get("start") if delivery else None

    # Prix en euros par unité indiquée dans la fiche (kg, L, etc.).
    unit_price = props.get("Prix unitaire (€)", {}).get("number")

    supplier_email = props.get("Email fournisseur", {}).get("email")

    stock: dict = {}

    stock["ingredient"] = ingredient
    stock["quantity"] = quantity
    stock["unit"] = unit
    stock["threshold"] = thresh
    stock["supplier"] = supplier
    stock["last_delivery"] = last_delivery
    stock["unit_price"] = unit_price
    stock["supplier_email"] = supplier_email

    return stock


async def list_stocks(
    client: AsyncClient,
    data_source_id: str,
) -> list[dict]:
    """Retrieve all stock records with pagination and parse each ingredient."""
    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
    )
    return [parse_stock_page(page) for page in pages]


async def find_stock(
    client: AsyncClient,
    data_source_id: str,
    ingredient: str,
    *,
    prefer_exact: bool = True,
) -> dict:
    """Order placement opts out of disambiguation to require one Notion match."""

    ingredient = ingredient.strip()
    if ingredient == "":
        raise InvalidQuery("Précise un ingrédient.")

    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
        filter={
            "property": "Ingrédient",
            "title": {"contains": ingredient},
        },
    )

    if not pages:
        return {"error": "ingredient_not_found"}

    if prefer_exact:
        pages = prefer_exact_titles(pages, "Ingrédient", ingredient)
    if len(pages) == 1:
        return parse_stock_page(pages[0])

    return {
        "error": "ambiguous_ingredient",
        "candidates": [page_title(page, "Ingrédient") for page in pages],
    }
