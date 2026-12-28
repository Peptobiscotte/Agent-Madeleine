import pytest

from src.services.sales import SalesQuery, summarize_sales


def test_inclusive_bounds_and_ties():
    """GIVEN equal unit sales on the first and last requested dates
    WHEN limiting the quantity ranking to one place
    THEN both leaders appear alphabetically despite different revenue.
    """
    rows = [
        dict(date="2026-02-15", product="Pain", sold_quantity=4, ca_euro=6),
        dict(date="2026-02-12", product="Croissant", sold_quantity=4, ca_euro=5),
        dict(date="2026-02-16", product="Flan", sold_quantity=8, ca_euro=20),
    ]
    query = SalesQuery("2026-02-12", "2026-02-15", "quantity", 1)
    summary = summarize_sales(rows, query)
    assert [item["product"] for item in summary["products"]] == [
        "Croissant", "Pain",
    ]
    assert summary["total_quantity"] == 8


def test_no_records_and_recorded_zero(sales):
    """GIVEN a day with no sales data
    WHEN a zero sale is later recorded
    THEN unknown revenue becomes zero and the share stays undefined.
    """
    query = SalesQuery("2026-02-03", "2026-02-03")
    assert summarize_sales(sales, query)["total_revenue"] is None
    zero = dict(product="Pain", date=query.start_date, sold_quantity=0, ca_euro=0)
    result = summarize_sales([zero], query)
    assert result["total_revenue"] == 0
    assert result["products"][0]["revenue_share_percent"] is None


@pytest.mark.parametrize("args", [
    {"start_date": "2026-02-31"},
    {"start_date": "2026-02-02", "end_date": "2026-02-01"},
    {"limit": 0},
])
def test_invalid_query(args):
    """GIVEN an invalid date, reversed range or nonpositive limit
    WHEN constructing the query
    THEN validation fails before any sales are needed.
    """
    with pytest.raises(ValueError):
        SalesQuery(**args)
