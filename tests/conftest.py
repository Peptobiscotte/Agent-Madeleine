import pytest


@pytest.fixture
def sales():
    """Synthetic rows reproducing benchmark totals, not a Notion export."""
    rows = [
        ("2026-01-31", "Hors période", 1500, 4000),
        ("2026-02-02", "Baguette tradition", 1263, 1641.90),
        ("2026-02-02", "Croissant pur beurre", 562, 786.80),
        ("2026-02-12", "Baguette tradition", 40, 52),
        ("2026-02-12", "Croissant pur beurre", 60, 84),
        ("2026-02-12", "Baguette tradition", 40, 52),
        ("2026-02-15", "Pain au chocolat", 412, 618),
        ("2026-02-15", "Tarte", 115, 575),
        ("2026-03-01", "Hors période", 1500, 4000),
    ]
    return [
        dict(date=date, product=name, sold_quantity=units, ca_euro=revenue)
        for date, name, units, revenue in rows
    ]
