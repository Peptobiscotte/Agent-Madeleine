from email.errors import HeaderParseError
from email.headerregistry import Address
from email.message import EmailMessage
from math import isfinite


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
