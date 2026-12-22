from datetime import date as Date

from notion_client import AsyncClient
from notion_client.helpers import async_collect_paginated_api


def parse_sales_page(page: dict) -> dict:
    """Convert a Notion sales page; revenue is in euros and day is optional."""
    props = page["properties"]

    product_selection = props.get("Produit", {}).get("select")
    product_name = product_selection.get("name") if product_selection else None
    if not isinstance(product_name, str) or not product_name.strip():
        raise ValueError("Nom de produit manquant.")
    product_name = product_name.strip()

    ca_euro = props.get("CA (€)", {}).get("number")
    if ca_euro is None:
        raise ValueError(f"CA manquant pour {product_name}.")

    sold_quantity = props.get("Quantité vendue", {}).get("number")
    if sold_quantity is None:
        raise ValueError(f"Quantité vendue manquante pour {product_name}.")

    sale_date = props.get("Date", {}).get("date")
    date_value = sale_date.get("start") if sale_date else None
    if not isinstance(date_value, str) or not date_value.strip():
        raise ValueError(f"Date manquante pour {product_name}.")

    day_selection = props.get("Jour", {}).get("select")
    day = (day_selection or {}).get("name") or None

    return {
        "product": product_name,
        "ca_euro": ca_euro,
        "sold_quantity": sold_quantity,
        "date": date_value,
        "day": day,
    }


async def list_sales(
    client: AsyncClient,
    data_source_id: str,
) -> list[dict]:
    """Retrieve all sales records with pagination and parse each."""
    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
    )
    return [parse_sales_page(page) for page in pages]


async def find_sales(
    client: AsyncClient,
    data_source_id: str,
    date: str,
) -> list[dict]:
    """Retrieve and parse all recorded sales for a YYYY-MM-DD calendar date.

    Validate the date before querying Notion and retrieve every result page.
    An empty list means no records were found, not necessarily zero sales.
    """

    date = date.strip()
    if not date:
        raise ValueError("Date de vente vide.")
    try:
        parsed_date = Date.fromisoformat(date)
    except ValueError as error:
        raise ValueError(
            "Date de vente invalide : utilise le format YYYY-MM-DD."
        ) from error
    if parsed_date.isoformat() != date:
        raise ValueError(
            "La date de vente doit respecter le format YYYY-MM-DD."
        )

    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
        filter={
            "property": "Date",
            "date": {"equals": date},
        },
    )

    return [parse_sales_page(page) for page in pages]
