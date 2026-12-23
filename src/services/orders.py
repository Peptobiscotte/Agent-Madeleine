import asyncio
from datetime import date as Date
from email.errors import HeaderParseError
from email.headerregistry import Address
from email.message import EmailMessage
from math import isfinite

from notion_client import AsyncClient

from ..integrations.notion_orders import (
    create_supplier_order,
    find_supplier_order,
)
from ..integrations.smtp import send_email


def prepare_supplier_order(
    stock: dict,
    quantity: float,
    unit: str,
) -> dict:
    """Validate and prepare one supplier order without external side effects.

    Quantity must be positive and finite. Units must match the stock record;
    no conversion is performed. The supplier and recipient come from Notion.
    estimated_price is in euros, or None when the unit price is unknown.

    Raises:
        ValueError: The stock lookup failed or order information is invalid.
    """
    if not isinstance(stock, dict):
        raise ValueError("La fiche de stock doit être un dictionnaire.")
    if stock.get("error") == "ingredient_not_found":
        raise ValueError("Ingrédient introuvable : commande impossible.")
    if stock.get("error") == "ambiguous_ingredient":
        raise ValueError(
            "Plusieurs ingrédients correspondent : précise lequel."
        )
    if stock.get("error"):
        raise ValueError("La recherche du stock a échoué.")

    if (
        isinstance(quantity, bool)
        or not isinstance(quantity, (int, float))
        or not isfinite(quantity)
        or quantity <= 0
    ):
        raise ValueError("La quantité doit être un nombre positif et fini.")

    ingredient = stock.get("ingredient")
    supplier = stock.get("supplier")
    supplier_email = stock.get("supplier_email")
    stock_unit = stock.get("unit")
    for label, value in (
        ("Ingrédient", ingredient),
        ("Fournisseur", supplier),
        ("Email fournisseur", supplier_email),
        ("Unité du stock", stock_unit),
        ("Unité demandée", unit),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} manquant ou invalide.")

    ingredient = ingredient.strip()
    supplier = supplier.strip()
    supplier_email = supplier_email.strip()
    stock_unit = stock_unit.strip()
    unit = unit.strip()
    if unit != stock_unit:
        raise ValueError(
            f"Unité incompatible : demande en {unit}, stock en {stock_unit}. "
            "Aucune conversion automatique n'est effectuée."
        )

    try:
        address = Address(addr_spec=supplier_email)
    except (ValueError, HeaderParseError) as error:
        raise ValueError("Email fournisseur invalide.") from error
    if (
        not address.username
        or not address.domain
        or any(character.isspace() for character in supplier_email)
    ):
        raise ValueError("Email fournisseur invalide.")

    unit_price = stock.get("unit_price")
    estimated_price = None
    if unit_price is not None:
        if (
            isinstance(unit_price, bool)
            or not isinstance(unit_price, (int, float))
            or not isfinite(unit_price)
            or unit_price < 0
        ):
            raise ValueError(
                "Le prix unitaire doit être positif ou nul et fini."
            )
        estimated_price = quantity * unit_price
        if not isfinite(estimated_price):
            raise ValueError("Le montant estimé dépasse la limite de calcul.")

    return {
        "ingredient": ingredient,
        "quantity": quantity,
        "unit": unit,
        "supplier": supplier,
        "supplier_email": supplier_email,
        "estimated_price": estimated_price,
    }


def build_supplier_order_email(
    order: dict,
    sender: str,
) -> EmailMessage:
    message = EmailMessage()

    message["From"] = sender
    message["To"] = order["supplier_email"]
    message["Subject"] = f"Commande de {order['ingredient']}"

    body = (
        "Bonjour,\n\n"
        f"Je souhaite commander {order['quantity']:g} "
        f"{order['unit']} de {order['ingredient']} "
        "pour la boulangerie Chez Madeleine.\n\n"
        "Merci de me confirmer la disponibilité "
        "et la date de livraison possible.\n\n"
        "Madeleine Croûton\n"
        "Chez Madeleine - Boulangerie Artisanale\n"
    )

    message.set_content(body)

    return message


async def send_supplier_order(
    client: AsyncClient,
    data_source_id: str,
    order: dict,
    reference: str,
    order_date: str,
    sender: str,
    smtp_config: dict,
) -> dict:
    """Send a prepared order, then record it in Notion.

    order must come from prepare_supplier_order. Validate metadata and SMTP
    configuration before sending. Run blocking SMTP work in another thread.
    SMTP errors propagate and prevent the Notion write.

    If Notion fails after SMTP succeeds, return email_sent=True and
    notion_saved=False with the original order, date and reference. The write
    is unconfirmed: check Notion for that reference before retrying only the
    recording step. Calling this function again would send another email.
    No automatic retry or persistent recovery is implemented here.
    """
    for label, value in (
        ("Source Notion", data_source_id),
        ("Référence de commande", reference),
        ("Date de commande", order_date),
        ("Adresse d'expédition", sender),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} manquante ou invalide.")

    data_source_id = data_source_id.strip()
    reference = reference.strip()
    order_date = order_date.strip()
    sender = sender.strip()
    try:
        parsed_date = Date.fromisoformat(order_date)
    except ValueError as error:
        raise ValueError(
            "La date doit respecter le format YYYY-MM-DD."
        ) from error
    if parsed_date.isoformat() != order_date:
        raise ValueError("La date doit respecter le format YYYY-MM-DD.")

    try:
        address = Address(addr_spec=sender)
    except (ValueError, HeaderParseError) as error:
        raise ValueError("Adresse d'expédition invalide.") from error
    if (
        not address.username
        or not address.domain
        or any(character.isspace() for character in sender)
    ):
        raise ValueError("Adresse d'expédition invalide.")

    smtp_fields = {"host", "port", "username", "password"}
    if not isinstance(smtp_config, dict) or set(smtp_config) != smtp_fields:
        raise ValueError(
            "La configuration SMTP doit contenir host, port, username "
            "et password uniquement."
        )
    for field in ("host", "username", "password"):
        value = smtp_config[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Paramètre SMTP manquant ou invalide : {field}.")
    port = smtp_config["port"]
    if (
        isinstance(port, bool)
        or not isinstance(port, int)
        or not 1 <= port <= 65535
    ):
        raise ValueError("Le port SMTP doit être un entier entre 1 et 65535.")

    order_fields = {
        "ingredient", "quantity", "unit", "supplier", "supplier_email",
        "estimated_price",
    }
    if not isinstance(order, dict) or not order_fields.issubset(order):
        raise ValueError("La commande préparée est incomplète.")
    order = {field: order[field] for field in order_fields}
    message = build_supplier_order_email(order, sender)

    await asyncio.to_thread(send_email, message, **smtp_config)

    try:
        result = await create_supplier_order(
            client, data_source_id, order, reference, order_date,
        )
    except Exception:
        # SMTP has already succeeded. Do not retry the whole operation.
        # A remote write may have succeeded even if its response was lost.
        return {
            "reference": reference,
            "order": order,
            "order_date": order_date,
            "email_sent": True,
            "notion_saved": False,
            "notion_page_id": None,
            "notion_url": None,
            "status": "pending_notion",
            "error": "notion_write_unconfirmed",
        }

    return {**result, "email_sent": True, "notion_saved": True}


async def resume_supplier_order_recording(
    client: AsyncClient,
    data_source_id: str,
    partial_result: dict,
) -> dict:
    """Resume only the Notion recording of an already emailed order.

    Accept the partial result returned by send_supplier_order. Look up its
    original reference first: reuse an existing record, otherwise create it
    with the original order and date. Never call SMTP or modify partial_result.

    Invalid recovery data, duplicate references and Notion errors propagate.
    A failed lookup must not trigger creation. On failure, retain the original
    partial result and use this function again to check before another write.
    This check does not provide atomic uniqueness for concurrent recoveries.
    """
    if (
        not isinstance(partial_result, dict)
        or partial_result.get("email_sent") is not True
        or partial_result.get("notion_saved") is not False
    ):
        raise ValueError(
            "La reprise exige un email déjà envoyé et un enregistrement "
            "Notion non confirmé."
        )

    reference = partial_result.get("reference")
    order_date = partial_result.get("order_date")
    for label, value in (
        ("Source Notion", data_source_id),
        ("Référence de commande", reference),
        ("Date de commande", order_date),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} manquante ou invalide.")
    data_source_id = data_source_id.strip()
    reference = reference.strip()
    order_date = order_date.strip()
    try:
        parsed_date = Date.fromisoformat(order_date)
    except ValueError as error:
        raise ValueError(
            "La date doit respecter le format YYYY-MM-DD."
        ) from error
    if parsed_date.isoformat() != order_date:
        raise ValueError("La date doit respecter le format YYYY-MM-DD.")

    order = partial_result.get("order")
    order_fields = {
        "ingredient", "quantity", "unit", "supplier", "supplier_email",
        "estimated_price",
    }
    if not isinstance(order, dict) or not order_fields.issubset(order):
        raise ValueError("La commande préparée est incomplète.")
    order = {field: order[field] for field in order_fields}

    result = await find_supplier_order(client, data_source_id, reference)
    if result is None:
        result = await create_supplier_order(
            client, data_source_id, order, reference, order_date,
        )

    return {**result, "email_sent": True, "notion_saved": True}
