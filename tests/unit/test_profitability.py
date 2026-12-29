import pytest

from src.services.profitability import calculate_profitability


CROISSANT = {
    "product": "Croissant pur beurre",
    "selling_price_ttc": 1.40,
    "cost_price": 0.42,
}


@pytest.mark.parametrize(("quantity", "scenario", "expected"), [
    (100, {"price_delta": 0.10}, 108),
    (200, {"price_delta": 0.10}, 216),
    (622, {"price_delta": 0}, 609.56),
    (622, {"price_delta": 0.10}, 671.76),
    (746, {"discount_percent": 5}, 678.86),
])
def test_benchmark_totals(quantity, scenario, expected):
    """GIVEN the benchmark croissant price and cost
    WHEN applying a Q4, Q5 or Q8 scenario at its specified volume
    THEN the simulated price minus cost matches the reference total.
    """
    result = calculate_profitability(CROISSANT, quantity=quantity, **scenario)
    assert result["simulated_total_difference"] == expected


@pytest.mark.parametrize(("scenario", "price"), [
    ({"new_price": 1.005}, 1.01),
    ({"new_price": 0}, 0),
    ({"discount_percent": 100}, 0),
])
def test_unit_price(scenario, price):
    """GIVEN a simulation without a quantity
    WHEN the price is zero or falls on a half-cent
    THEN the unit price rounds half up and no total is inferred.
    """
    result = calculate_profitability(CROISSANT, **scenario)
    assert result["simulated_price_ttc"] == price
    assert result["simulated_total_difference"] is None


@pytest.mark.parametrize("scenario", [
    {"new_price": -1},
    {"price_delta": 0, "discount_percent": 10},
    {"price_delta": 0, "quantity": 0},
])
def test_invalid_scenario(scenario):
    """GIVEN a valid product
    WHEN the price, combination of adjustments or quantity is invalid
    THEN the calculation refuses the scenario.
    """
    with pytest.raises(ValueError):
        calculate_profitability(CROISSANT, **scenario)
