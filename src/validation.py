from datetime import date


class InvalidQuery(ValueError):
    """Invalid read arguments with a message suitable for the user."""


def query_date(value: str) -> str:
    value = value.strip()
    message = "Précise une date valide au format YYYY-MM-DD."
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise InvalidQuery(message) from exc
    if parsed.isoformat() != value:
        raise InvalidQuery(message)
    return value
