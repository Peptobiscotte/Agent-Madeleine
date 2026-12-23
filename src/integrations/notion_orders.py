from datetime import date as Date

from notion_client import AsyncClient
from notion_client.helpers import async_collect_paginated_api


def parse_order_page(page: dict) -> dict:
    """Convert a Notion order page into order details and page metadata.

    The reference is required. Missing optional fields are None, including
    incomplete draft fields. estimated_price is in euros and zero is valid.
    ordered_products and notes remain text, without inferring quantities or
    units from their contents. Preserve the recorded status and date.
    """
    props = page["properties"]
    reference = "".join(
        fragment["plain_text"]
        for fragment in props.get("Référence commande", {}).get("title", [])
    ).strip()
    if not reference:
        raise ValueError("Référence de commande manquante.")

    supplier = props.get("Fournisseur", {}).get("select")
    status = props.get("Statut", {}).get("select")
    order_date = props.get("Date commande", {}).get("date")
    ordered_products = "".join(
        fragment["plain_text"]
        for fragment in props.get("Produits commandés", {}).get(
            "rich_text", [],
        )
    ).strip() or None
    notes = "".join(
        fragment["plain_text"]
        for fragment in props.get("Notes", {}).get("rich_text", [])
    ).strip() or None

    return {
        "reference": reference,
        "supplier": (supplier or {}).get("name") or None,
        "supplier_email": props.get("Email envoyé à", {}).get("email") or None,
        "order_date": order_date.get("start") if order_date else None,
        "ordered_products": ordered_products,
        "estimated_price": props.get("Montant estimé (€)", {}).get("number"),
        "status": (status or {}).get("name") or None,
        "notes": notes,
        "notion_page_id": page["id"],
        "notion_url": page["url"],
    }


async def create_supplier_order(
    client: AsyncClient,
    data_source_id: str,
    order: dict,
    reference: str,
    order_date: str,
) -> dict:

    page = await client.pages.create(
        parent={
            "type": "data_source_id",
            "data_source_id": data_source_id,
        },
        properties={
            "Référence commande": {
                "title": [
                    {"text": {"content": reference}}
                ],
            },
            "Fournisseur": {
                "select": {"name": order["supplier"]},
            },
            "Statut": {
                "select": {"name": "Envoyée"},
            },
            "Email envoyé à": {
                "email": order["supplier_email"]
            },
            "Date commande": {
                "date": {"start": order_date}
            },
            "Montant estimé (€)": {
                "number": order["estimated_price"]
            },
            "Produits commandés": {
                "rich_text": [
                    {
                        "text": {
                            "content": (
                                f"{order['quantity']:g} {order['unit']} "
                                f"de {order['ingredient']}"
                            ),
                        },
                    }
                ],
            },
        },
    )

    return {
        "reference": reference,
        "notion_page_id": page["id"],
        "notion_url": page["url"],
        "status": "Envoyée",
    }


async def find_supplier_order(
    client: AsyncClient,
    data_source_id: str,
    reference: str,
) -> dict | None:
    """Find one supplier order by its exact reference, including all pages.

    Return None if no record matches, otherwise return its reference, Notion
    ID, URL and recorded status. A missing status is None, not "Envoyée".
    Reject empty references and duplicate matches with ValueError. Notion
    errors propagate so a failed lookup cannot be mistaken for an absence.
    """
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError("Référence de commande vide ou invalide.")
    reference = reference.strip()

    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
        filter={
            "property": "Référence commande",
            "title": {"equals": reference},
        },
    )
    if not pages:
        return None
    if len(pages) > 1:
        raise ValueError(
            f"Plusieurs commandes portent la référence {reference}."
        )

    page = pages[0]
    status = page["properties"].get("Statut", {}).get("select")
    return {
        "reference": reference,
        "notion_page_id": page["id"],
        "notion_url": page["url"],
        "status": status.get("name") if status else None,
    }


async def list_orders(
    client: AsyncClient,
    data_source_id: str,
) -> list[dict]:
    """Retrieve and parse all orders with pagination, including every status.

    An empty list means no order records were returned.
    """
    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
    )
    return [parse_order_page(page) for page in pages]


async def find_orders(
    client: AsyncClient,
    data_source_id: str,
    date: str,
) -> list[dict]:
    """Retrieve and parse all orders for a YYYY-MM-DD calendar date.

    Validate the date before querying Date commande. Retrieve every result
    page and include all matching statuses. An empty list means no records
    were found for that date. Notion errors propagate to the caller.
    """
    if not isinstance(date, str) or not date.strip():
        raise ValueError("Date de commande vide ou invalide.")
    date = date.strip()
    try:
        parsed_date = Date.fromisoformat(date)
    except ValueError as error:
        raise ValueError(
            "Date de commande invalide : utilise le format YYYY-MM-DD."
        ) from error
    if parsed_date.isoformat() != date:
        raise ValueError("La date doit respecter le format YYYY-MM-DD.")

    pages = await async_collect_paginated_api(
        client.data_sources.query,
        data_source_id=data_source_id,
        filter={
            "property": "Date commande",
            "date": {"equals": date},
        },
    )
    return [parse_order_page(page) for page in pages]
