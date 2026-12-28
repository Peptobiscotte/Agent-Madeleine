from notion_client import AsyncClient
from notion_client.helpers import async_collect_paginated_api

from ..validation import InvalidQuery
from .notion import page_title, prefer_exact_titles


def parse_product_page(page: dict) -> dict:
    """Convert a Notion product page into catalog data.

    Prices are in euros and the recorded margin is already a percentage.
    Missing category, preparation time or main ingredients
     are returned as None.
    """
    props = page["properties"]

    product_name = page_title(page, "Produit")
    if not product_name:
        raise ValueError("Nom de produit manquant.")

    selling_price_ttc = props["Prix de vente TTC (€)"]["number"]
    if selling_price_ttc is None:
        raise ValueError(f"Prix de vente TTC manquant pour {product_name}.")

    cost_price = props["Coût de revient (€)"]["number"]
    if cost_price is None:
        raise ValueError(f"Coût de revient manquant pour {product_name}.")

    margin_formula = props["Marge (%)"]["formula"]
    if (
        not isinstance(margin_formula, dict)
        or margin_formula.get("type") != "number"
    ):
        raise ValueError(
            f"La marge doit être une formule numérique pour {product_name}."
        )
    margin_percent = margin_formula.get("number")
    if margin_percent is None:
        raise ValueError(f"Marge manquante pour {product_name}.")

    available = props["Disponible"]["checkbox"]
    if not isinstance(available, bool):
        raise ValueError(
            f"Disponibilité non renseignée ou invalide pour {product_name}."
        )

    category_selection = props.get("Catégorie", {}).get("select")
    category = category_selection.get("name") if category_selection else None

    preparation_minutes = props.get("Temps de préparation (min)", {}).get(
        "number"
    )
    ingredient_fragments = props.get("Ingrédients principaux", {}).get(
        "rich_text", []
    )
    main_ingredients = "".join(
        fragment["plain_text"]
        for fragment in ingredient_fragments
    ).strip() or None

    return {
        "product": product_name,
        "selling_price_ttc": selling_price_ttc,
        "cost_price": cost_price,
        "margin_percent": margin_percent,
        "category": category,
        "available": available,
        "preparation_minutes": preparation_minutes,
        "main_ingredients": main_ingredients,
    }


async def list_products(
    client: AsyncClient,
    data_source_id: str,
) -> list[dict]:
    """Retrieve all catalog records with pagination.

    Include unavailable products and use the same parser as individual lookups.
    """
    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
    )
    return [parse_product_page(page) for page in pages]


async def find_product(
    client: AsyncClient,
    data_source_id: str,
    product: str,
) -> dict:
    """Find a catalog product by partial name, reporting missing
     or ambiguous matches.
    """
    product = product.strip()
    if not product:
        raise InvalidQuery("Précise un produit.")

    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
        filter={
            "property": "Produit",
            "title": {"contains": product},
        },
    )

    if not pages:
        return {"error": "product_not_found"}

    pages = prefer_exact_titles(pages, "Produit", product)
    if len(pages) == 1:
        return parse_product_page(pages[0])

    return {
        "error": "ambiguous_product",
        "candidates": [page_title(page, "Produit") for page in pages],
    }
