from decimal import Decimal, DecimalException, ROUND_HALF_UP


def _number(value: float, label: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} doit être un nombre.")
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError(f"{label} doit être un nombre fini.")
    return number


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_profitability(
    product: dict,
    *,
    new_price: float | None = None,
    price_delta: float | None = None,
    discount_percent: float | None = None,
    quantity: int | None = None,
) -> dict:
    """Simulate a price change using an already resolved catalog product.

    Exactly one of new_price, price_delta or discount_percent is required.
    Discounts apply to the current price. Negative deltas are allowed, but
    no price or cost may be negative. Quantity must be a positive integer
    when provided; otherwise totals remain None. Zero-valued prices, costs
    and adjustments are valid. A 100 percent discount is allowed.

    Prices, the recorded cost and monetary results are rounded to cents
    with ROUND_HALF_UP using Decimal. Totals use these normalized amounts.
    Differences mean selling price TTC minus recorded cost, whose tax basis
    is unknown. They are indicative, not net profit. Do not recalculate or
    overwrite the catalog's margin_percent, or forecast changes in demand.
    This function performs no external calls and does not modify product.

    Raises:
        ValueError: Invalid product data, scenario, quantity or numeric range.
    """
    if not isinstance(product, dict) or product.get("error"):
        raise ValueError("Une fiche produit unique et valide est nécessaire.")
    name = product.get("product")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Nom de produit manquant.")

    scenarios = {
        "new_price": new_price,
        "price_delta": price_delta,
        "discount_percent": discount_percent,
    }
    selected = [
        (key, value) for key, value in scenarios.items() if value is not None
    ]
    if len(selected) != 1:
        raise ValueError(
            "Choisis une seule modification : nouveau prix, variation "
            "en euros ou remise en pourcentage."
        )
    if quantity is not None and (
        isinstance(quantity, bool)
        or not isinstance(quantity, int)
        or quantity <= 0
    ):
        raise ValueError(
            "La quantité doit être un entier strictement positif."
        )

    try:
        price = _number(product.get("selling_price_ttc"), "Le prix TTC")
        cost = _number(product.get("cost_price"), "Le coût de revient")
        if price < 0 or cost < 0:
            raise ValueError(
                "Le prix et le coût doivent être positifs ou nuls."
            )
        price = _money(price)
        cost = _money(cost)

        scenario, value = selected[0]
        adjustment = _number(value, "La modification de prix")
        if scenario == "new_price":
            simulated_price = adjustment
        elif scenario == "price_delta":
            simulated_price = price + adjustment
        else:
            if not 0 <= adjustment <= 100:
                raise ValueError(
                    "La remise doit être comprise entre 0 et 100 %."
                )
            simulated_price = price * (1 - adjustment / Decimal("100"))

        if simulated_price < 0:
            raise ValueError("Le prix simulé ne peut pas être négatif.")
        simulated_price = _money(simulated_price)
        current_difference = _money(price - cost)
        simulated_difference = _money(simulated_price - cost)
        difference_change = _money(simulated_difference - current_difference)

        current_total = None
        simulated_total = None
        total_change = None
        if quantity is not None:
            current_total = float(_money(current_difference * quantity))
            simulated_total = float(_money(simulated_difference * quantity))
            total_change = float(_money(difference_change * quantity))
    except DecimalException as error:
        raise ValueError(
            "Les valeurs dépassent la précision disponible pour ce calcul."
        ) from error

    return {
        "product": name.strip(),
        "currency": "EUR",
        "scenario": scenario,
        "current_price_ttc": float(price),
        "simulated_price_ttc": float(simulated_price),
        "cost_price": float(cost),
        "current_unit_difference": float(current_difference),
        "simulated_unit_difference": float(simulated_difference),
        "unit_difference_change": float(difference_change),
        "quantity": quantity,
        "current_total_difference": current_total,
        "simulated_total_difference": simulated_total,
        "total_difference_change": total_change,
        "assumptions": [
            "Coût de revient inchangé.",
            "Quantité vendue supposée inchangée ; effet sur la demande "
            "non simulé.",
            "Écarts indicatifs entre prix TTC et coût enregistré, dont la "
            "base fiscale est inconnue. Ce ne sont pas des bénéfices nets.",
        ],
    }
