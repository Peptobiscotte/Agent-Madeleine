from notion_client import AsyncClient
from notion_client.helpers import async_collect_paginated_api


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
