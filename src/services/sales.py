from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal

from ..validation import InvalidQuery, query_date


@dataclass(frozen=True)
class SalesQuery:
    """Inclusive calendar bounds. Validate before fetching any rows."""

    start_date: str | None = None
    end_date: str | None = None
    sort_by: Literal["revenue", "quantity"] = "revenue"
    limit: int | None = None

    def __post_init__(self):
        for bound in (self.start_date, self.end_date):
            if bound is not None and query_date(bound) != bound:
                raise InvalidQuery("Format de date attendu : YYYY-MM-DD.")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise InvalidQuery("La date de début dépasse la date de fin.")
        if self.sort_by not in ("revenue", "quantity"):
            raise InvalidQuery("Classement inconnu.")
        if self.limit is not None and (type(self.limit) is not int or self.limit < 1):
            raise InvalidQuery("La limite doit être un entier positif.")


def _rounded(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def summarize_sales(rows: list[dict], query: SalesQuery) -> dict:
    """Group recorded sales by product. Missing days never imply zero sales."""
    totals = {}
    days = set()
    row_count = 0
    for row in rows:
        day = date.fromisoformat(row["date"].split("T")[0]).isoformat()
        if query.start_date and day < query.start_date:
            continue
        if query.end_date and day > query.end_date:
            continue

        days.add(day)
        row_count += 1
        product = row["product"]
        item = totals.setdefault(product, {
            "product": product, "quantity": 0, "revenue": Decimal(0),
        })
        item["quantity"] += row["sold_quantity"]
        item["revenue"] += Decimal(str(row["ca_euro"]))

    revenue = sum((item["revenue"] for item in totals.values()), Decimal(0))
    quantity = sum(item["quantity"] for item in totals.values())
    ranked = sorted(
        totals.values(),
        key=lambda item: (-item[query.sort_by], item["product"].casefold(), item["product"]),
    )
    if query.limit and len(ranked) > query.limit:
        cutoff = ranked[query.limit - 1][query.sort_by]
        ranked = [item for item in ranked if item[query.sort_by] >= cutoff]

    return {
        "start_date": query.start_date,
        "end_date": query.end_date,
        "first_recorded_date": min(days, default=None),
        "last_recorded_date": max(days, default=None),
        "days_with_records": len(days),
        "row_count": row_count,
        "total_revenue": _rounded(revenue) if days else None,
        "total_quantity": quantity if days else None,
        "sort_by": query.sort_by,
        "products": [
            {
                "product": item["product"],
                "quantity": item["quantity"],
                "revenue": _rounded(item["revenue"]),
                "revenue_share_percent": (
                    _rounded(100 * item["revenue"] / revenue) if revenue else None
                ),
            }
            for item in ranked
        ],
    }
